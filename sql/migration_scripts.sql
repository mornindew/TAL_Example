-- ============================================================================
-- Data Migration Scripts: Enscribe to Cloud SQL
-- 
-- These scripts handle the migration of data from NonStop Enscribe 
-- hierarchical database to Cloud SQL relational database while preserving
-- data integrity and transaction semantics.
--
-- Migration Strategy:
-- 1. Extract data from Enscribe files using COBOL/TAL utilities
-- 2. Transform binary structures to relational format
-- 3. Load data with proper validation and constraint checking
-- 4. Verify data integrity and completeness
-- ============================================================================

-- ============================================================================
-- Phase 1: Pre-migration validation and setup
-- ============================================================================

-- Create migration tracking table
CREATE TABLE IF NOT EXISTS migration_log (
    migration_id        INT AUTO_INCREMENT PRIMARY KEY,
    migration_phase     VARCHAR(50) NOT NULL,
    table_name          VARCHAR(50),
    records_processed   INT DEFAULT 0,
    records_successful  INT DEFAULT 0,
    records_failed      INT DEFAULT 0,
    start_time          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time            TIMESTAMP NULL,
    status              ENUM('RUNNING', 'COMPLETED', 'FAILED') DEFAULT 'RUNNING',
    error_message       TEXT,
    INDEX idx_migration_phase (migration_phase),
    INDEX idx_migration_status (status)
);

-- Create temporary staging tables for data validation
CREATE TABLE migration_accounts_staging (
    -- Raw Enscribe data fields
    enscribe_acct_id        CHAR(8) NOT NULL,
    enscribe_holder_name    CHAR(30) NOT NULL,
    enscribe_acct_type      CHAR(10) NOT NULL,
    enscribe_balance        INT NOT NULL,          -- FIXED(2) cents
    enscribe_available_bal  INT NOT NULL,          -- FIXED(2) cents
    enscribe_pin_block      CHAR(8) NOT NULL,
    enscribe_pin_attempts   INT NOT NULL,
    enscribe_acct_status    INT NOT NULL,
    enscribe_acct_flags     INT NOT NULL,
    
    -- Validation flags
    validation_status       ENUM('PENDING', 'VALID', 'INVALID') DEFAULT 'PENDING',
    validation_errors       TEXT,
    
    -- Migration tracking
    created_at              TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    migrated_at             TIMESTAMP NULL,
    
    PRIMARY KEY (enscribe_acct_id)
);

CREATE TABLE migration_audit_staging (
    -- Raw Enscribe audit_rec fields
    enscribe_julian_ts      BIGINT NOT NULL,       -- JULIANTIMESTAMP
    enscribe_seq_num        INT NOT NULL,
    enscribe_txn_type       INT NOT NULL,
    enscribe_src_acct_id    CHAR(8) NOT NULL,
    enscribe_dst_acct_id    CHAR(8),
    enscribe_txn_amount     INT NOT NULL,          -- FIXED(2) cents
    enscribe_balance_after  INT NOT NULL,          -- FIXED(2) cents
    enscribe_txn_status     INT NOT NULL,
    enscribe_terminal_id    INT NOT NULL,
    enscribe_node_number    INT NOT NULL,
    
    -- Validation and conversion
    converted_timestamp     TIMESTAMP(6) NULL,
    validation_status       ENUM('PENDING', 'VALID', 'INVALID') DEFAULT 'PENDING',
    validation_errors       TEXT,
    
    -- Migration tracking
    created_at              TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    migrated_at             TIMESTAMP NULL,
    
    PRIMARY KEY (enscribe_julian_ts, enscribe_seq_num)
);

-- ============================================================================
-- Phase 2: Data extraction utilities
-- ============================================================================

-- Stored procedure to log migration progress
DELIMITER //
CREATE PROCEDURE log_migration_progress(
    IN p_phase VARCHAR(50),
    IN p_table_name VARCHAR(50),
    IN p_processed INT,
    IN p_successful INT,
    IN p_failed INT,
    IN p_status VARCHAR(20),
    IN p_error_message TEXT
)
BEGIN
    INSERT INTO migration_log (
        migration_phase, table_name, records_processed,
        records_successful, records_failed, status, error_message
    ) VALUES (
        p_phase, p_table_name, p_processed,
        p_successful, p_failed, p_status, p_error_message
    );
END//
DELIMITER ;

-- Function to convert NonStop JULIANTIMESTAMP to SQL TIMESTAMP
-- JULIANTIMESTAMP is microseconds since January 1, 2000 00:00:00 UTC
DELIMITER //
CREATE FUNCTION convert_julian_timestamp(julian_microseconds BIGINT)
RETURNS TIMESTAMP(6)
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE base_timestamp TIMESTAMP(6) DEFAULT '2000-01-01 00:00:00.000000';
    DECLARE result_timestamp TIMESTAMP(6);
    
    -- Add microseconds to base timestamp
    SET result_timestamp = DATE_ADD(base_timestamp, 
                                   INTERVAL julian_microseconds MICROSECOND);
    
    RETURN result_timestamp;
END//
DELIMITER ;

-- Function to validate Enscribe account ID format
DELIMITER //
CREATE FUNCTION validate_account_id(acct_id CHAR(8))
RETURNS BOOLEAN
READS SQL DATA
DETERMINISTIC
BEGIN
    -- Account ID should be 'ACC-' followed by 4 digits
    IF acct_id REGEXP '^ACC-[0-9]{4}$' THEN
        RETURN TRUE;
    ELSE
        RETURN FALSE;
    END IF;
END//
DELIMITER ;

-- Function to validate monetary amounts
DELIMITER //
CREATE FUNCTION validate_monetary_amount(cents_amount INT)
RETURNS BOOLEAN
READS SQL DATA
DETERMINISTIC
BEGIN
    -- Check for reasonable monetary limits (prevent overflow)
    IF cents_amount >= -99999999999 AND cents_amount <= 99999999999 THEN
        RETURN TRUE;
    ELSE
        RETURN FALSE;
    END IF;
END//
DELIMITER ;

-- ============================================================================
-- Phase 3: Data validation procedures
-- ============================================================================

-- Validate staged account data
DELIMITER //
CREATE PROCEDURE validate_staged_accounts()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_acct_id CHAR(8);
    DECLARE v_balance INT;
    DECLARE v_available_bal INT;
    DECLARE v_acct_type CHAR(10);
    DECLARE v_acct_status INT;
    DECLARE v_errors TEXT DEFAULT '';
    
    DECLARE account_cursor CURSOR FOR
        SELECT enscribe_acct_id, enscribe_balance, enscribe_available_bal,
               enscribe_acct_type, enscribe_acct_status
        FROM migration_accounts_staging
        WHERE validation_status = 'PENDING';
    
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    
    OPEN account_cursor;
    
    validation_loop: LOOP
        FETCH account_cursor INTO v_acct_id, v_balance, v_available_bal,
                                 v_acct_type, v_acct_status;
        
        IF done THEN
            LEAVE validation_loop;
        END IF;
        
        SET v_errors = '';
        
        -- Validate account ID format
        IF NOT validate_account_id(TRIM(v_acct_id)) THEN
            SET v_errors = CONCAT(v_errors, 'Invalid account ID format; ');
        END IF;
        
        -- Validate monetary amounts
        IF NOT validate_monetary_amount(v_balance) THEN
            SET v_errors = CONCAT(v_errors, 'Invalid balance amount; ');
        END IF;
        
        IF NOT validate_monetary_amount(v_available_bal) THEN
            SET v_errors = CONCAT(v_errors, 'Invalid available balance; ');
        END IF;
        
        -- Validate account type
        IF TRIM(v_acct_type) NOT IN ('CHECKING', 'SAVINGS', 'BUSINESS') THEN
            SET v_errors = CONCAT(v_errors, 'Invalid account type; ');
        END IF;
        
        -- Validate account status
        IF v_acct_status NOT IN (0, 1, 2, 3) THEN
            SET v_errors = CONCAT(v_errors, 'Invalid account status; ');
        END IF;
        
        -- Update validation status
        UPDATE migration_accounts_staging
        SET validation_status = IF(v_errors = '', 'VALID', 'INVALID'),
            validation_errors = IF(v_errors = '', NULL, v_errors)
        WHERE enscribe_acct_id = v_acct_id;
        
    END LOOP;
    
    CLOSE account_cursor;
END//
DELIMITER ;

-- Validate staged audit data
DELIMITER //
CREATE PROCEDURE validate_staged_audit()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_julian_ts BIGINT;
    DECLARE v_seq_num INT;
    DECLARE v_txn_type INT;
    DECLARE v_src_acct CHAR(8);
    DECLARE v_dst_acct CHAR(8);
    DECLARE v_amount INT;
    DECLARE v_balance_after INT;
    DECLARE v_errors TEXT DEFAULT '';
    DECLARE v_converted_ts TIMESTAMP(6);
    
    DECLARE audit_cursor CURSOR FOR
        SELECT enscribe_julian_ts, enscribe_seq_num, enscribe_txn_type,
               enscribe_src_acct_id, enscribe_dst_acct_id,
               enscribe_txn_amount, enscribe_balance_after
        FROM migration_audit_staging
        WHERE validation_status = 'PENDING';
    
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    
    OPEN audit_cursor;
    
    audit_loop: LOOP
        FETCH audit_cursor INTO v_julian_ts, v_seq_num, v_txn_type,
                               v_src_acct, v_dst_acct, v_amount, v_balance_after;
        
        IF done THEN
            LEAVE audit_loop;
        END IF;
        
        SET v_errors = '';
        
        -- Convert and validate timestamp
        BEGIN
            DECLARE CONTINUE HANDLER FOR SQLEXCEPTION
            BEGIN
                SET v_errors = CONCAT(v_errors, 'Invalid timestamp conversion; ');
                SET v_converted_ts = NULL;
            END;
            
            SET v_converted_ts = convert_julian_timestamp(v_julian_ts);
        END;
        
        -- Validate transaction type
        IF v_txn_type NOT BETWEEN 1 AND 7 THEN
            SET v_errors = CONCAT(v_errors, 'Invalid transaction type; ');
        END IF;
        
        -- Validate source account
        IF NOT validate_account_id(TRIM(v_src_acct)) THEN
            SET v_errors = CONCAT(v_errors, 'Invalid source account ID; ');
        END IF;
        
        -- Validate destination account (if present)
        IF v_dst_acct IS NOT NULL AND TRIM(v_dst_acct) != '' THEN
            IF NOT validate_account_id(TRIM(v_dst_acct)) THEN
                SET v_errors = CONCAT(v_errors, 'Invalid destination account ID; ');
            END IF;
        END IF;
        
        -- Validate monetary amounts
        IF NOT validate_monetary_amount(v_amount) THEN
            SET v_errors = CONCAT(v_errors, 'Invalid transaction amount; ');
        END IF;
        
        IF NOT validate_monetary_amount(v_balance_after) THEN
            SET v_errors = CONCAT(v_errors, 'Invalid balance after amount; ');
        END IF;
        
        -- Update validation status
        UPDATE migration_audit_staging
        SET validation_status = IF(v_errors = '', 'VALID', 'INVALID'),
            validation_errors = IF(v_errors = '', NULL, v_errors),
            converted_timestamp = v_converted_ts
        WHERE enscribe_julian_ts = v_julian_ts AND enscribe_seq_num = v_seq_num;
        
    END LOOP;
    
    CLOSE audit_cursor;
END//
DELIMITER ;

-- ============================================================================
-- Phase 4: Data migration procedures
-- ============================================================================

-- Migrate validated account data
DELIMITER //
CREATE PROCEDURE migrate_accounts()
BEGIN
    DECLARE v_processed INT DEFAULT 0;
    DECLARE v_successful INT DEFAULT 0;
    DECLARE v_failed INT DEFAULT 0;
    DECLARE v_error_msg TEXT DEFAULT '';
    
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        GET DIAGNOSTICS CONDITION 1
            v_error_msg = MESSAGE_TEXT;
        
        CALL log_migration_progress(
            'ACCOUNT_MIGRATION', 'accounts', v_processed,
            v_successful, v_failed, 'FAILED', v_error_msg
        );
        
        ROLLBACK;
    END;
    
    START TRANSACTION;
    
    -- Log migration start
    CALL log_migration_progress(
        'ACCOUNT_MIGRATION', 'accounts', 0, 0, 0, 'RUNNING', NULL
    );
    
    -- Insert valid accounts
    INSERT INTO accounts (
        account_id, holder_name, account_type,
        balance, available_balance, pin_hash,
        pin_attempts, account_status, account_flags
    )
    SELECT 
        TRIM(enscribe_acct_id),
        TRIM(enscribe_holder_name),
        TRIM(enscribe_acct_type),
        enscribe_fixed2_to_decimal(enscribe_balance),
        enscribe_fixed2_to_decimal(enscribe_available_bal),
        CONCAT('migrated_', enscribe_pin_block),  -- Placeholder hash
        enscribe_pin_attempts,
        enscribe_acct_status,
        enscribe_acct_flags
    FROM migration_accounts_staging
    WHERE validation_status = 'VALID';
    
    -- Get migration statistics
    SELECT COUNT(*) INTO v_processed FROM migration_accounts_staging;
    SELECT COUNT(*) INTO v_successful FROM migration_accounts_staging WHERE validation_status = 'VALID';
    SET v_failed = v_processed - v_successful;
    
    -- Update staging table
    UPDATE migration_accounts_staging
    SET migrated_at = CURRENT_TIMESTAMP
    WHERE validation_status = 'VALID';
    
    -- Log completion
    CALL log_migration_progress(
        'ACCOUNT_MIGRATION', 'accounts', v_processed,
        v_successful, v_failed, 'COMPLETED', NULL
    );
    
    COMMIT;
END//
DELIMITER ;

-- Migrate validated audit data
DELIMITER //
CREATE PROCEDURE migrate_audit_log()
BEGIN
    DECLARE v_processed INT DEFAULT 0;
    DECLARE v_successful INT DEFAULT 0;
    DECLARE v_failed INT DEFAULT 0;
    DECLARE v_error_msg TEXT DEFAULT '';
    
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        GET DIAGNOSTICS CONDITION 1
            v_error_msg = MESSAGE_TEXT;
        
        CALL log_migration_progress(
            'AUDIT_MIGRATION', 'audit_log', v_processed,
            v_successful, v_failed, 'FAILED', v_error_msg
        );
        
        ROLLBACK;
    END;
    
    START TRANSACTION;
    
    -- Log migration start
    CALL log_migration_progress(
        'AUDIT_MIGRATION', 'audit_log', 0, 0, 0, 'RUNNING', NULL
    );
    
    -- Insert valid audit records
    INSERT INTO audit_log (
        transaction_timestamp, sequence_number, transaction_type,
        source_account_id, destination_account_id,
        transaction_amount, balance_after, transaction_status,
        terminal_id, node_number
    )
    SELECT 
        converted_timestamp,
        enscribe_seq_num,
        enscribe_txn_type,
        TRIM(enscribe_src_acct_id),
        CASE 
            WHEN TRIM(enscribe_dst_acct_id) = '' THEN NULL
            ELSE TRIM(enscribe_dst_acct_id)
        END,
        enscribe_fixed2_to_decimal(enscribe_txn_amount),
        enscribe_fixed2_to_decimal(enscribe_balance_after),
        enscribe_txn_status,
        enscribe_terminal_id,
        enscribe_node_number
    FROM migration_audit_staging
    WHERE validation_status = 'VALID'
    ORDER BY converted_timestamp, enscribe_seq_num;
    
    -- Get migration statistics
    SELECT COUNT(*) INTO v_processed FROM migration_audit_staging;
    SELECT COUNT(*) INTO v_successful FROM migration_audit_staging WHERE validation_status = 'VALID';
    SET v_failed = v_processed - v_successful;
    
    -- Update staging table
    UPDATE migration_audit_staging
    SET migrated_at = CURRENT_TIMESTAMP
    WHERE validation_status = 'VALID';
    
    -- Log completion
    CALL log_migration_progress(
        'AUDIT_MIGRATION', 'audit_log', v_processed,
        v_successful, v_failed, 'COMPLETED', NULL
    );
    
    COMMIT;
END//
DELIMITER ;

-- ============================================================================
-- Phase 5: Data integrity verification
-- ============================================================================

-- Verify migrated data integrity
DELIMITER //
CREATE PROCEDURE verify_migration_integrity()
BEGIN
    DECLARE v_account_count_staging INT;
    DECLARE v_account_count_target INT;
    DECLARE v_audit_count_staging INT;
    DECLARE v_audit_count_target INT;
    DECLARE v_balance_sum_staging DECIMAL(15,2);
    DECLARE v_balance_sum_target DECIMAL(15,2);
    DECLARE v_integrity_errors TEXT DEFAULT '';
    
    -- Count records
    SELECT COUNT(*) INTO v_account_count_staging 
    FROM migration_accounts_staging WHERE validation_status = 'VALID';
    
    SELECT COUNT(*) INTO v_account_count_target FROM accounts;
    
    SELECT COUNT(*) INTO v_audit_count_staging 
    FROM migration_audit_staging WHERE validation_status = 'VALID';
    
    SELECT COUNT(*) INTO v_audit_count_target FROM audit_log;
    
    -- Verify record counts
    IF v_account_count_staging != v_account_count_target THEN
        SET v_integrity_errors = CONCAT(v_integrity_errors, 
            'Account count mismatch: staging=', v_account_count_staging,
            ', target=', v_account_count_target, '; ');
    END IF;
    
    IF v_audit_count_staging != v_audit_count_target THEN
        SET v_integrity_errors = CONCAT(v_integrity_errors,
            'Audit count mismatch: staging=', v_audit_count_staging,
            ', target=', v_audit_count_target, '; ');
    END IF;
    
    -- Verify balance totals
    SELECT SUM(enscribe_fixed2_to_decimal(enscribe_balance)) 
    INTO v_balance_sum_staging
    FROM migration_accounts_staging WHERE validation_status = 'VALID';
    
    SELECT SUM(balance) INTO v_balance_sum_target FROM accounts;
    
    IF ABS(v_balance_sum_staging - v_balance_sum_target) > 0.01 THEN
        SET v_integrity_errors = CONCAT(v_integrity_errors,
            'Balance sum mismatch: staging=', v_balance_sum_staging,
            ', target=', v_balance_sum_target, '; ');
    END IF;
    
    -- Log verification results
    CALL log_migration_progress(
        'INTEGRITY_VERIFICATION', 'all_tables', 
        v_account_count_staging + v_audit_count_staging,
        v_account_count_target + v_audit_count_target,
        0,
        IF(v_integrity_errors = '', 'COMPLETED', 'FAILED'),
        IF(v_integrity_errors = '', 'All integrity checks passed', v_integrity_errors)
    );
END//
DELIMITER ;

-- ============================================================================
-- Phase 6: Migration execution script
-- ============================================================================

-- Main migration procedure
DELIMITER //
CREATE PROCEDURE execute_full_migration()
BEGIN
    DECLARE v_error_msg TEXT DEFAULT '';
    
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        GET DIAGNOSTICS CONDITION 1
            v_error_msg = MESSAGE_TEXT;
        
        CALL log_migration_progress(
            'FULL_MIGRATION', 'all_tables', 0, 0, 0, 'FAILED', v_error_msg
        );
        
        ROLLBACK;
    END;
    
    -- Log migration start
    CALL log_migration_progress(
        'FULL_MIGRATION', 'all_tables', 0, 0, 0, 'RUNNING', 
        'Starting full migration from Enscribe to Cloud SQL'
    );
    
    -- Phase 1: Validate staged data
    CALL validate_staged_accounts();
    CALL validate_staged_audit();
    
    -- Phase 2: Migrate data
    CALL migrate_accounts();
    CALL migrate_audit_log();
    
    -- Phase 3: Verify integrity
    CALL verify_migration_integrity();
    
    -- Log completion
    CALL log_migration_progress(
        'FULL_MIGRATION', 'all_tables', 0, 0, 0, 'COMPLETED',
        'Full migration completed successfully'
    );
END//
DELIMITER ;

-- ============================================================================
-- Sample data loading for testing
-- ============================================================================

-- Load sample Enscribe account data
INSERT INTO migration_accounts_staging (
    enscribe_acct_id, enscribe_holder_name, enscribe_acct_type,
    enscribe_balance, enscribe_available_bal, enscribe_pin_block,
    enscribe_pin_attempts, enscribe_acct_status, enscribe_acct_flags
) VALUES 
('ACC-1004', 'John K. Martinez           ', 'CHECKING  ', 482000, 482000, 'PIN1234 ', 0, 0, 1),
('ACC-2081', 'Sarah L. Chen              ', 'SAVINGS   ', 1235000, 1235000, 'PIN5678 ', 0, 0, 0),
('ACC-5530', 'Demo Corp LLC              ', 'BUSINESS  ', 9821000, 9821000, 'PIN9999 ', 0, 0, 3);

-- Load sample Enscribe audit data
INSERT INTO migration_audit_staging (
    enscribe_julian_ts, enscribe_seq_num, enscribe_txn_type,
    enscribe_src_acct_id, enscribe_dst_acct_id, enscribe_txn_amount,
    enscribe_balance_after, enscribe_txn_status, enscribe_terminal_id,
    enscribe_node_number
) VALUES 
(631152000000000, 1, 1, 'ACC-1004', NULL, -10000, 472000, 0, 1001, 1),
(631152060000000, 2, 2, 'ACC-2081', NULL, 50000, 1285000, 0, 1002, 1),
(631152120000000, 3, 3, 'ACC-1004', 'ACC-2081', -20000, 452000, 0, 1001, 1);

-- ============================================================================
-- Cleanup procedures
-- ============================================================================

-- Clean up staging tables after successful migration
DELIMITER //
CREATE PROCEDURE cleanup_migration_staging()
BEGIN
    -- Archive staging data before cleanup (optional)
    CREATE TABLE IF NOT EXISTS migration_accounts_archive AS 
    SELECT *, CURRENT_TIMESTAMP as archived_at FROM migration_accounts_staging;
    
    CREATE TABLE IF NOT EXISTS migration_audit_archive AS
    SELECT *, CURRENT_TIMESTAMP as archived_at FROM migration_audit_staging;
    
    -- Drop staging tables
    DROP TABLE IF EXISTS migration_accounts_staging;
    DROP TABLE IF EXISTS migration_audit_staging;
    
    CALL log_migration_progress(
        'CLEANUP', 'staging_tables', 0, 0, 0, 'COMPLETED',
        'Staging tables cleaned up and archived'
    );
END//
DELIMITER ;

-- ============================================================================
-- Migration status and reporting
-- ============================================================================

-- View for migration status reporting
CREATE VIEW migration_status_report AS
SELECT 
    migration_phase,
    table_name,
    records_processed,
    records_successful,
    records_failed,
    ROUND((records_successful / records_processed) * 100, 2) as success_rate_pct,
    status,
    start_time,
    end_time,
    TIMESTAMPDIFF(SECOND, start_time, COALESCE(end_time, CURRENT_TIMESTAMP)) as duration_seconds,
    error_message
FROM migration_log
ORDER BY start_time DESC;

DELIMITER ;

-- Grant necessary permissions for migration user
-- GRANT SELECT, INSERT, UPDATE, DELETE ON *.* TO 'migration_user'@'%';
-- GRANT EXECUTE ON PROCEDURE execute_full_migration TO 'migration_user'@'%';
-- GRANT EXECUTE ON PROCEDURE cleanup_migration_staging TO 'migration_user'@'%';