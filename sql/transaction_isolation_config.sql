-- ============================================================================
-- Transaction Isolation Configuration for Cloud SQL ATM System
-- 
-- This configuration ensures ACID properties are maintained during migration
-- from NonStop TMF (Transaction Management Facility) to Cloud SQL.
-- 
-- NonStop TMF provides automatic transaction management with:
-- - Automatic rollback on process failure
-- - Distributed transaction coordination
-- - Record-level locking with deadlock detection
-- - Durable commits with write-ahead logging
--
-- Cloud SQL equivalent configuration:
-- - InnoDB storage engine for ACID compliance
-- - Appropriate isolation levels for different transaction types
-- - Deadlock detection and resolution
-- - Binary logging for point-in-time recovery
-- ============================================================================

-- ============================================================================
-- Global Transaction Configuration
-- ============================================================================

-- Set default storage engine to InnoDB for ACID compliance
SET GLOBAL default_storage_engine = 'InnoDB';

-- Configure InnoDB for optimal ACID performance
SET GLOBAL innodb_flush_log_at_trx_commit = 1;  -- Durability: flush log on commit
SET GLOBAL innodb_support_xa = ON;              -- XA transaction support
SET GLOBAL innodb_doublewrite = ON;             -- Prevent partial page writes
SET GLOBAL innodb_file_per_table = ON;          -- Separate tablespace per table

-- Transaction timeout settings
SET GLOBAL innodb_lock_wait_timeout = 50;       -- 50 seconds lock wait timeout
SET GLOBAL innodb_rollback_on_timeout = ON;     -- Rollback entire transaction on timeout

-- Deadlock detection and resolution
SET GLOBAL innodb_deadlock_detect = ON;         -- Enable deadlock detection
SET GLOBAL innodb_print_all_deadlocks = ON;     -- Log all deadlocks for analysis

-- Binary logging for point-in-time recovery
SET GLOBAL log_bin = ON;
SET GLOBAL binlog_format = 'ROW';               -- Row-based replication
SET GLOBAL sync_binlog = 1;                     -- Sync binary log on commit

-- ============================================================================
-- Transaction Isolation Level Definitions
-- ============================================================================

-- Default isolation level for ATM operations
-- REPEATABLE READ provides good balance of consistency and performance
SET GLOBAL transaction_isolation = 'REPEATABLE-READ';

-- ============================================================================
-- Session-Level Transaction Management Procedures
-- ============================================================================

-- Procedure to set appropriate isolation level for different transaction types
DELIMITER //
CREATE PROCEDURE set_transaction_isolation_for_operation(
    IN operation_type VARCHAR(20)
)
BEGIN
    CASE operation_type
        -- Account balance inquiries: READ COMMITTED sufficient
        WHEN 'BALANCE_INQUIRY' THEN
            SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
            
        -- Monetary transactions: SERIALIZABLE for maximum consistency
        WHEN 'WITHDRAWAL' THEN
            SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;
            
        WHEN 'DEPOSIT' THEN
            SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;
            
        WHEN 'TRANSFER' THEN
            SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;
            
        -- Session management: REPEATABLE READ
        WHEN 'SESSION_MGMT' THEN
            SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;
            
        -- Audit logging: READ COMMITTED (append-only)
        WHEN 'AUDIT_LOG' THEN
            SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
            
        -- Default: REPEATABLE READ
        ELSE
            SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;
    END CASE;
END//
DELIMITER ;

-- ============================================================================
-- ATM Transaction Management Framework
-- ============================================================================

-- Procedure to begin ATM transaction with proper isolation
DELIMITER //
CREATE PROCEDURE begin_atm_transaction(
    IN operation_type VARCHAR(20),
    IN account_id VARCHAR(8),
    OUT transaction_id VARCHAR(36),
    OUT status_code INT
)
BEGIN
    DECLARE v_account_status INT;
    DECLARE v_session_count INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET status_code = 10; -- STATUS_ERR_TMF equivalent
        SET transaction_id = NULL;
    END;
    
    -- Generate unique transaction ID
    SET transaction_id = UUID();
    
    -- Set appropriate isolation level
    CALL set_transaction_isolation_for_operation(operation_type);
    
    -- Begin transaction
    START TRANSACTION;
    
    -- Verify account exists and is accessible
    SELECT account_status INTO v_account_status
    FROM accounts 
    WHERE account_id = account_id
    FOR UPDATE;  -- Lock account record
    
    -- Check account status
    IF v_account_status IS NULL THEN
        SET status_code = 5; -- STATUS_ERR_NOT_FOUND
        ROLLBACK;
        RETURN;
    END IF;
    
    IF v_account_status != 0 THEN  -- 0 = ACTIVE
        SET status_code = 8; -- STATUS_ERR_ACCT_LOCKED
        ROLLBACK;
        RETURN;
    END IF;
    
    -- Check for concurrent sessions on same account
    SELECT COUNT(*) INTO v_session_count
    FROM sessions
    WHERE account_id = account_id 
      AND session_state BETWEEN 1 AND 7  -- Active session states
      AND session_id != transaction_id;
    
    IF v_session_count > 0 THEN
        SET status_code = 6; -- STATUS_ERR_TXN_ABORT (concurrent access)
        ROLLBACK;
        RETURN;
    END IF;
    
    SET status_code = 0; -- STATUS_SUCCESS
END//
DELIMITER ;

-- Procedure to commit ATM transaction with audit logging
DELIMITER //
CREATE PROCEDURE commit_atm_transaction(
    IN transaction_id VARCHAR(36),
    IN operation_type VARCHAR(20),
    IN account_id VARCHAR(8),
    IN amount DECIMAL(12,2),
    IN terminal_id INT,
    OUT status_code INT
)
BEGIN
    DECLARE v_balance_after DECIMAL(12,2);
    DECLARE v_txn_type_id INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET status_code = 10; -- STATUS_ERR_TMF
    END;
    
    -- Get current balance for audit
    SELECT balance INTO v_balance_after
    FROM accounts
    WHERE account_id = account_id;
    
    -- Map operation type to transaction type ID
    SET v_txn_type_id = CASE operation_type
        WHEN 'WITHDRAWAL' THEN 1
        WHEN 'DEPOSIT' THEN 2
        WHEN 'TRANSFER_DR' THEN 3
        WHEN 'TRANSFER_CR' THEN 4
        WHEN 'BALANCE_INQUIRY' THEN 5
        ELSE 0
    END;
    
    -- Insert audit record
    INSERT INTO audit_log (
        transaction_timestamp, sequence_number, transaction_type,
        source_account_id, transaction_amount, balance_after,
        transaction_status, terminal_id, node_number
    ) VALUES (
        NOW(6),
        UNIX_TIMESTAMP(NOW(6)) % 1000000,
        v_txn_type_id,
        account_id,
        amount,
        v_balance_after,
        0, -- STATUS_SUCCESS
        terminal_id,
        1  -- Default node number
    );
    
    -- Commit transaction
    COMMIT;
    SET status_code = 0; -- STATUS_SUCCESS
END//
DELIMITER ;

-- Procedure to abort ATM transaction
DELIMITER //
CREATE PROCEDURE abort_atm_transaction(
    IN transaction_id VARCHAR(36),
    IN error_code INT,
    OUT status_code INT
)
BEGIN
    -- Rollback transaction
    ROLLBACK;
    
    -- Log the abort (optional)
    INSERT INTO migration_log (
        migration_phase, table_name, records_processed,
        records_successful, records_failed, status, error_message
    ) VALUES (
        'TRANSACTION_ABORT', 'atm_transaction', 1, 0, 1, 'FAILED',
        CONCAT('Transaction ', transaction_id, ' aborted with error code ', error_code)
    );
    
    SET status_code = error_code;
END//
DELIMITER ;

-- ============================================================================
-- Deadlock Handling and Retry Logic
-- ============================================================================

-- Procedure to handle deadlock with automatic retry
DELIMITER //
CREATE PROCEDURE execute_with_deadlock_retry(
    IN operation_type VARCHAR(20),
    IN account_id VARCHAR(8),
    IN amount DECIMAL(12,2),
    IN terminal_id INT,
    IN max_retries INT,
    OUT final_status INT
)
BEGIN
    DECLARE retry_count INT DEFAULT 0;
    DECLARE transaction_id VARCHAR(36);
    DECLARE operation_status INT;
    DECLARE deadlock_occurred BOOLEAN DEFAULT FALSE;
    
    retry_loop: WHILE retry_count < max_retries DO
        SET deadlock_occurred = FALSE;
        
        BEGIN
            DECLARE CONTINUE HANDLER FOR 1213 -- ER_LOCK_DEADLOCK
            BEGIN
                SET deadlock_occurred = TRUE;
                ROLLBACK;
            END;
            
            -- Begin transaction
            CALL begin_atm_transaction(operation_type, account_id, transaction_id, operation_status);
            
            IF operation_status != 0 THEN
                SET final_status = operation_status;
                LEAVE retry_loop;
            END IF;
            
            -- Perform the actual operation based on type
            CASE operation_type
                WHEN 'WITHDRAWAL' THEN
                    CALL process_withdrawal(account_id, amount, operation_status);
                WHEN 'DEPOSIT' THEN
                    CALL process_deposit(account_id, amount, operation_status);
                WHEN 'TRANSFER' THEN
                    CALL process_transfer(account_id, amount, operation_status);
                ELSE
                    SET operation_status = 1; -- Invalid operation
            END CASE;
            
            IF operation_status = 0 AND NOT deadlock_occurred THEN
                -- Commit successful transaction
                CALL commit_atm_transaction(transaction_id, operation_type, 
                                          account_id, amount, terminal_id, operation_status);
                SET final_status = operation_status;
                LEAVE retry_loop;
            END IF;
            
        END;
        
        IF deadlock_occurred THEN
            SET retry_count = retry_count + 1;
            -- Exponential backoff: wait 2^retry_count milliseconds
            SELECT SLEEP(POWER(2, retry_count) / 1000);
        ELSE
            SET final_status = operation_status;
            LEAVE retry_loop;
        END IF;
        
    END WHILE;
    
    -- If we exhausted retries due to deadlocks
    IF retry_count >= max_retries AND deadlock_occurred THEN
        SET final_status = 6; -- STATUS_ERR_TXN_ABORT
    END IF;
END//
DELIMITER ;

-- ============================================================================
-- Connection and Session Management
-- ============================================================================

-- Procedure to configure session for ATM operations
DELIMITER //
CREATE PROCEDURE configure_atm_session()
BEGIN
    -- Set session-specific transaction settings
    SET SESSION autocommit = 0;                    -- Manual transaction control
    SET SESSION sql_mode = 'STRICT_TRANS_TABLES';  -- Strict mode for data integrity
    SET SESSION innodb_lock_wait_timeout = 30;     -- 30 second lock timeout
    
    -- Set appropriate isolation level
    SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;
    
    -- Enable query cache for read operations
    SET SESSION query_cache_type = ON;
END//
DELIMITER ;

-- ============================================================================
-- Monitoring and Diagnostics
-- ============================================================================

-- View for monitoring transaction performance
CREATE VIEW transaction_performance_monitor AS
SELECT 
    DATE(al.transaction_timestamp) as transaction_date,
    al.transaction_type,
    tt.type_name,
    COUNT(*) as transaction_count,
    AVG(al.transaction_amount) as avg_amount,
    SUM(al.transaction_amount) as total_amount,
    COUNT(CASE WHEN al.transaction_status != 0 THEN 1 END) as failed_count,
    ROUND(
        (COUNT(CASE WHEN al.transaction_status = 0 THEN 1 END) / COUNT(*)) * 100, 2
    ) as success_rate_pct
FROM audit_log al
JOIN transaction_types tt ON al.transaction_type = tt.type_id
WHERE al.transaction_timestamp >= DATE_SUB(NOW(), INTERVAL 30 DAY)
GROUP BY DATE(al.transaction_timestamp), al.transaction_type, tt.type_name
ORDER BY transaction_date DESC, transaction_type;

-- View for monitoring deadlocks and lock waits
CREATE VIEW lock_monitoring AS
SELECT 
    DATE(created_at) as log_date,
    COUNT(CASE WHEN error_message LIKE '%deadlock%' THEN 1 END) as deadlock_count,
    COUNT(CASE WHEN error_message LIKE '%lock wait timeout%' THEN 1 END) as timeout_count,
    COUNT(*) as total_errors
FROM migration_log
WHERE status = 'FAILED'
  AND created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
GROUP BY DATE(created_at)
ORDER BY log_date DESC;

-- ============================================================================
-- Backup and Recovery Configuration
-- ============================================================================

-- Procedure to create consistent backup point
DELIMITER //
CREATE PROCEDURE create_backup_checkpoint(
    OUT checkpoint_lsn BIGINT,
    OUT checkpoint_time TIMESTAMP
)
BEGIN
    -- Flush all tables to ensure consistency
    FLUSH TABLES WITH READ LOCK;
    
    -- Get current LSN for point-in-time recovery
    SELECT VARIABLE_VALUE INTO checkpoint_lsn
    FROM INFORMATION_SCHEMA.GLOBAL_STATUS
    WHERE VARIABLE_NAME = 'Innodb_lsn_current';
    
    SET checkpoint_time = NOW();
    
    -- Release locks
    UNLOCK TABLES;
    
    -- Log checkpoint creation
    INSERT INTO migration_log (
        migration_phase, table_name, records_processed,
        records_successful, records_failed, status, error_message
    ) VALUES (
        'BACKUP_CHECKPOINT', 'all_tables', 0, 0, 0, 'COMPLETED',
        CONCAT('Backup checkpoint created at LSN ', checkpoint_lsn)
    );
END//
DELIMITER ;

-- ============================================================================
-- Performance Optimization Settings
-- ============================================================================

-- Optimize InnoDB buffer pool for ATM workload
SET GLOBAL innodb_buffer_pool_size = 1073741824;  -- 1GB buffer pool
SET GLOBAL innodb_buffer_pool_instances = 4;       -- Multiple instances for concurrency
SET GLOBAL innodb_flush_method = 'O_DIRECT';       -- Direct I/O for better performance

-- Optimize for high-concurrency OLTP workload
SET GLOBAL innodb_thread_concurrency = 0;          -- Unlimited thread concurrency
SET GLOBAL innodb_read_io_threads = 4;             -- Read I/O threads
SET GLOBAL innodb_write_io_threads = 4;            -- Write I/O threads

-- Configure adaptive hash index for frequent key lookups
SET GLOBAL innodb_adaptive_hash_index = ON;

-- ============================================================================
-- Security and Compliance Settings
-- ============================================================================

-- Enable general query log for audit compliance (if required)
-- SET GLOBAL general_log = ON;
-- SET GLOBAL general_log_file = '/var/log/mysql/atm_general.log';

-- Enable slow query log for performance monitoring
SET GLOBAL slow_query_log = ON;
SET GLOBAL long_query_time = 2.0;  -- Log queries taking more than 2 seconds
SET GLOBAL log_queries_not_using_indexes = ON;

-- SSL/TLS configuration for encrypted connections
-- SET GLOBAL require_secure_transport = ON;

DELIMITER ;

-- ============================================================================
-- Usage Examples and Testing
-- ============================================================================

/*
-- Example: Configure session for ATM operations
CALL configure_atm_session();

-- Example: Execute withdrawal with deadlock retry
CALL execute_with_deadlock_retry('WITHDRAWAL', 'ACC-1004', 100.00, 1001, 3, @status);
SELECT @status as final_status;

-- Example: Create backup checkpoint
CALL create_backup_checkpoint(@lsn, @time);
SELECT @lsn as checkpoint_lsn, @time as checkpoint_time;

-- Example: Monitor transaction performance
SELECT * FROM transaction_performance_monitor WHERE transaction_date >= CURDATE() - INTERVAL 7 DAY;

-- Example: Check for deadlocks and timeouts
SELECT * FROM lock_monitoring WHERE log_date >= CURDATE() - INTERVAL 1 DAY;
*/