-- ============================================================================
-- Cloud SQL Schema for ATM Transaction Processing System
-- Migration from NonStop Enscribe hierarchical database to relational model
-- 
-- This schema maps Enscribe record structures (account_rec, audit_rec, 
-- session_rec) to normalized relational tables while preserving ACID 
-- properties and data integrity constraints.
--
-- Key Design Decisions:
-- 1. FIXED(2) monetary values mapped to DECIMAL(12,2) for precision
-- 2. Enscribe key-sequenced files mapped to tables with proper PKs/FKs
-- 3. PIN blocks replaced with secure hash storage
-- 4. Timestamps added for audit trails and data lineage
-- 5. Transaction isolation levels configured for ACID compliance
-- ============================================================================

-- Set transaction isolation level for ACID compliance
-- This ensures consistent reads and prevents phantom reads
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;

-- ============================================================================
-- ACCOUNTS Table
-- Maps from Enscribe account_rec structure (80 bytes)
-- Primary entity for customer account information
-- ============================================================================
CREATE TABLE accounts (
    -- Primary key: maps from acct_id field (8-byte ASCII key)
    account_id          VARCHAR(8) NOT NULL PRIMARY KEY,
    
    -- Customer information: maps from holder_name (30-byte space-padded)
    holder_name         VARCHAR(30) NOT NULL,
    
    -- Account classification: maps from acct_type (10-byte space-padded)
    -- Values: 'CHECKING', 'SAVINGS', 'BUSINESS'
    account_type        VARCHAR(10) NOT NULL 
        CHECK (account_type IN ('CHECKING', 'SAVINGS', 'BUSINESS')),
    
    -- Monetary fields: FIXED(2) scaled integers converted to DECIMAL(12,2)
    -- Enscribe stores as cents (multiply by 100), SQL stores as dollars.cents
    balance             DECIMAL(12,2) NOT NULL DEFAULT 0.00
        CHECK (balance >= -999999999.99 AND balance <= 999999999.99),
    
    available_balance   DECIMAL(12,2) NOT NULL DEFAULT 0.00
        CHECK (available_balance >= -999999999.99 AND available_balance <= 999999999.99),
    
    -- Security: PIN block replaced with secure hash for PCI compliance
    -- Original: 8-byte ISO-0 PIN block (HSM-encrypted)
    -- Migration: Convert to bcrypt/scrypt hash with salt
    pin_hash            VARCHAR(64) NOT NULL,
    
    -- Authentication tracking: maps from pin_attempts field
    pin_attempts        INTEGER NOT NULL DEFAULT 0
        CHECK (pin_attempts >= 0 AND pin_attempts <= 3),
    
    -- Account status: maps from acct_status field
    -- 0=ACTIVE, 1=FROZEN, 2=LOCKED, 3=CLOSED
    account_status      INTEGER NOT NULL DEFAULT 0
        CHECK (account_status IN (0, 1, 2, 3)),
    
    -- Feature flags: maps from acct_flags bit field
    -- b0=overdraft, b1=wire, b2=international
    account_flags       INTEGER NOT NULL DEFAULT 0,
    
    -- Audit fields (not in original Enscribe structure)
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_accounts_holder_name ON accounts(holder_name);
CREATE INDEX idx_accounts_type ON accounts(account_type);
CREATE INDEX idx_accounts_status ON accounts(account_status);
CREATE INDEX idx_accounts_updated ON accounts(updated_at);

-- ============================================================================
-- AUDIT_LOG Table  
-- Maps from Enscribe audit_rec structure (64 bytes)
-- Immutable transaction audit trail for regulatory compliance
-- ============================================================================
CREATE TABLE audit_log (
    -- Surrogate primary key (auto-increment)
    -- Original Enscribe key: julian_timestamp(8) + sequence_num(4)
    audit_id                BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    
    -- Timestamp: maps from julian_ts field (JULIANTIMESTAMP microseconds)
    -- Converted from NonStop Julian format to standard SQL TIMESTAMP
    transaction_timestamp   TIMESTAMP(6) NOT NULL,
    
    -- Sequence number: maps from seq_num field for uniqueness within second
    sequence_number         INTEGER NOT NULL,
    
    -- Transaction classification: maps from txn_type field
    -- Values: 1=WITHDRAWAL, 2=DEPOSIT, 3=TRANSFER_DR, 4=TRANSFER_CR, 
    --         5=BALANCE_INQ, 6=SESSION_START, 7=SESSION_END
    transaction_type        INTEGER NOT NULL
        CHECK (transaction_type BETWEEN 1 AND 7),
    
    -- Account references: maps from src_acct_id and dst_acct_id fields
    source_account_id       VARCHAR(8) NOT NULL,
    destination_account_id  VARCHAR(8) NULL,  -- NULL for non-transfer transactions
    
    -- Monetary amount: maps from txn_amount FIXED(2) field
    transaction_amount      DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    
    -- Balance after transaction: maps from balance_after FIXED(2) field
    balance_after          DECIMAL(12,2) NOT NULL,
    
    -- Result status: maps from txn_status field
    -- Values from STATUS_* literals in ATMDEF.TAL
    transaction_status     INTEGER NOT NULL,
    
    -- System identification: maps from terminal_id and node_number fields
    terminal_id            INTEGER NOT NULL,
    node_number           INTEGER NOT NULL,
    
    -- Foreign key constraints
    FOREIGN KEY (source_account_id) REFERENCES accounts(account_id),
    FOREIGN KEY (destination_account_id) REFERENCES accounts(account_id)
);

-- Indexes for audit queries and compliance reporting
CREATE INDEX idx_audit_timestamp ON audit_log(transaction_timestamp);
CREATE INDEX idx_audit_source_acct ON audit_log(source_account_id);
CREATE INDEX idx_audit_dest_acct ON audit_log(destination_account_id);
CREATE INDEX idx_audit_type ON audit_log(transaction_type);
CREATE INDEX idx_audit_terminal ON audit_log(terminal_id);
CREATE INDEX idx_audit_status ON audit_log(transaction_status);

-- Unique constraint on original Enscribe composite key
CREATE UNIQUE INDEX idx_audit_enscribe_key ON audit_log(transaction_timestamp, sequence_number);

-- ============================================================================
-- SESSIONS Table
-- Maps from Enscribe session_rec structure (48 bytes)  
-- Active ATM session state (originally in-memory only)
-- ============================================================================
CREATE TABLE sessions (
    -- Primary key: UUID for distributed session management
    -- Original: in-memory structure, no persistent key
    session_id              VARCHAR(36) NOT NULL PRIMARY KEY,
    
    -- Account reference: maps from acct_id field
    account_id              VARCHAR(8) NULL,  -- NULL until authenticated
    
    -- State machine: maps from session_state field
    -- Values: 0=IDLE, 1=CARD_READ, 2=PIN_ENTRY, 3=AUTHED, 4=TXN_SELECT,
    --         5=TXN_AMOUNT, 6=TXN_CONFIRM, 7=RECEIPT, 8=SESSION_END
    session_state           INTEGER NOT NULL DEFAULT 0
        CHECK (session_state BETWEEN 0 AND 8),
    
    -- Authentication tracking: maps from pin_attempts field
    pin_attempts            INTEGER NOT NULL DEFAULT 0
        CHECK (pin_attempts >= 0 AND pin_attempts <= 3),
    
    -- Transaction staging: maps from pending_amount FIXED(2) field
    pending_amount          DECIMAL(12,2) NULL,
    
    -- Transfer destination: maps from xfer_dest field
    transfer_destination    VARCHAR(8) NULL,
    
    -- Session timing: maps from session_start_ts JULIANTIMESTAMP field
    session_start_time      TIMESTAMP NOT NULL,
    
    -- Terminal identification: maps from terminal_id field
    terminal_id             INTEGER NOT NULL,
    
    -- Session attributes: maps from session_flags bit field
    session_flags           INTEGER NOT NULL DEFAULT 0,
    
    -- Audit fields
    created_at              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign key constraints
    FOREIGN KEY (account_id) REFERENCES accounts(account_id),
    FOREIGN KEY (transfer_destination) REFERENCES accounts(account_id)
);

-- Indexes for session management
CREATE INDEX idx_sessions_account ON sessions(account_id);
CREATE INDEX idx_sessions_terminal ON sessions(terminal_id);
CREATE INDEX idx_sessions_state ON sessions(session_state);
CREATE INDEX idx_sessions_start_time ON sessions(session_start_time);

-- ============================================================================
-- TRANSACTION_LIMITS Table
-- Business rules and limits (originally hardcoded literals in ATMDEF.TAL)
-- Externalized for runtime configuration
-- ============================================================================
CREATE TABLE transaction_limits (
    limit_type              VARCHAR(20) NOT NULL PRIMARY KEY,
    limit_amount            DECIMAL(12,2) NOT NULL,
    description             VARCHAR(100) NOT NULL,
    effective_date          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Insert default limits from ATMDEF.TAL literals
INSERT INTO transaction_limits (limit_type, limit_amount, description) VALUES
('WITHDRAWAL_MAX', 1000.00, 'Maximum withdrawal amount per transaction'),
('DEPOSIT_MAX', 50000.00, 'Maximum deposit amount per transaction'), 
('TRANSFER_MAX', 25000.00, 'Maximum transfer amount per transaction');

-- ============================================================================
-- ACCOUNT_TYPES Table
-- Reference data for account type validation
-- ============================================================================
CREATE TABLE account_types (
    type_code               VARCHAR(10) NOT NULL PRIMARY KEY,
    type_name               VARCHAR(50) NOT NULL,
    description             VARCHAR(200),
    is_active               BOOLEAN NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Insert reference data
INSERT INTO account_types (type_code, type_name, description) VALUES
('CHECKING', 'Checking Account', 'Standard checking account with debit access'),
('SAVINGS', 'Savings Account', 'Interest-bearing savings account'),
('BUSINESS', 'Business Account', 'Commercial business checking account');

-- ============================================================================
-- TRANSACTION_TYPES Table  
-- Reference data for transaction type validation
-- ============================================================================
CREATE TABLE transaction_types (
    type_id                 INTEGER NOT NULL PRIMARY KEY,
    type_name               VARCHAR(20) NOT NULL,
    description             VARCHAR(100),
    is_monetary             BOOLEAN NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Insert reference data from TXN_* literals
INSERT INTO transaction_types (type_id, type_name, description, is_monetary) VALUES
(1, 'WITHDRAWAL', 'Cash withdrawal from account', TRUE),
(2, 'DEPOSIT', 'Cash or check deposit to account', TRUE),
(3, 'TRANSFER_DR', 'Debit leg of account transfer', TRUE),
(4, 'TRANSFER_CR', 'Credit leg of account transfer', TRUE),
(5, 'BALANCE_INQ', 'Account balance inquiry', FALSE),
(6, 'SESSION_START', 'ATM session initiation', FALSE),
(7, 'SESSION_END', 'ATM session termination', FALSE);

-- ============================================================================
-- Views for backward compatibility and reporting
-- ============================================================================

-- Account summary view with calculated fields
CREATE VIEW account_summary AS
SELECT 
    a.account_id,
    a.holder_name,
    a.account_type,
    a.balance,
    a.available_balance,
    a.account_status,
    CASE a.account_status 
        WHEN 0 THEN 'ACTIVE'
        WHEN 1 THEN 'FROZEN' 
        WHEN 2 THEN 'LOCKED'
        WHEN 3 THEN 'CLOSED'
    END as status_description,
    a.pin_attempts,
    a.created_at,
    a.updated_at
FROM accounts a;

-- Transaction history view with type descriptions
CREATE VIEW transaction_history AS
SELECT 
    al.audit_id,
    al.transaction_timestamp,
    al.source_account_id,
    al.destination_account_id,
    tt.type_name as transaction_type_name,
    al.transaction_amount,
    al.balance_after,
    al.transaction_status,
    al.terminal_id
FROM audit_log al
JOIN transaction_types tt ON al.transaction_type = tt.type_id
ORDER BY al.transaction_timestamp DESC;

-- Active sessions view
CREATE VIEW active_sessions AS
SELECT 
    s.session_id,
    s.account_id,
    a.holder_name,
    s.session_state,
    CASE s.session_state
        WHEN 0 THEN 'IDLE'
        WHEN 1 THEN 'CARD_READ'
        WHEN 2 THEN 'PIN_ENTRY'
        WHEN 3 THEN 'AUTHENTICATED'
        WHEN 4 THEN 'TRANSACTION_SELECT'
        WHEN 5 THEN 'TRANSACTION_AMOUNT'
        WHEN 6 THEN 'TRANSACTION_CONFIRM'
        WHEN 7 THEN 'RECEIPT'
        WHEN 8 THEN 'SESSION_END'
    END as state_description,
    s.terminal_id,
    s.session_start_time,
    s.updated_at
FROM sessions s
LEFT JOIN accounts a ON s.account_id = a.account_id
WHERE s.session_state NOT IN (0, 8);  -- Exclude idle and ended sessions

-- ============================================================================
-- Triggers for audit trail and data integrity
-- ============================================================================

-- Update timestamp trigger for accounts
DELIMITER //
CREATE TRIGGER accounts_update_timestamp 
    BEFORE UPDATE ON accounts
    FOR EACH ROW
BEGIN
    SET NEW.updated_at = CURRENT_TIMESTAMP;
END//

-- Update timestamp trigger for sessions  
CREATE TRIGGER sessions_update_timestamp
    BEFORE UPDATE ON sessions 
    FOR EACH ROW
BEGIN
    SET NEW.updated_at = CURRENT_TIMESTAMP;
END//

-- Prevent modification of audit log (immutable)
CREATE TRIGGER audit_log_immutable
    BEFORE UPDATE ON audit_log
    FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit log records are immutable';
END//

-- Prevent deletion of audit log records
CREATE TRIGGER audit_log_no_delete
    BEFORE DELETE ON audit_log
    FOR EACH ROW  
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit log records cannot be deleted';
END//
DELIMITER ;

-- ============================================================================
-- Stored procedures for common operations
-- ============================================================================

-- Procedure to safely update account balance (maintains ACID properties)
DELIMITER //
CREATE PROCEDURE update_account_balance(
    IN p_account_id VARCHAR(8),
    IN p_amount DECIMAL(12,2),
    IN p_transaction_type INTEGER,
    IN p_terminal_id INTEGER,
    OUT p_new_balance DECIMAL(12,2),
    OUT p_status INTEGER
)
BEGIN
    DECLARE v_current_balance DECIMAL(12,2);
    DECLARE v_available_balance DECIMAL(12,2);
    DECLARE v_account_status INTEGER;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_status = 9; -- STATUS_ERR_FILE_IO equivalent
    END;
    
    START TRANSACTION;
    
    -- Lock account record for update
    SELECT balance, available_balance, account_status
    INTO v_current_balance, v_available_balance, v_account_status
    FROM accounts 
    WHERE account_id = p_account_id
    FOR UPDATE;
    
    -- Check account status
    IF v_account_status != 0 THEN
        SET p_status = 8; -- STATUS_ERR_ACCT_LOCKED
        ROLLBACK;
        LEAVE proc_exit;
    END IF;
    
    -- Calculate new balance
    SET p_new_balance = v_current_balance + p_amount;
    
    -- Check for sufficient funds on debits
    IF p_amount < 0 AND p_new_balance < 0 THEN
        SET p_status = 2; -- STATUS_ERR_INSUFF_FUNDS
        ROLLBACK;
        LEAVE proc_exit;
    END IF;
    
    -- Update account balance
    UPDATE accounts 
    SET balance = p_new_balance,
        available_balance = p_new_balance
    WHERE account_id = p_account_id;
    
    -- Insert audit record
    INSERT INTO audit_log (
        transaction_timestamp, sequence_number, transaction_type,
        source_account_id, transaction_amount, balance_after,
        transaction_status, terminal_id, node_number
    ) VALUES (
        NOW(6), 
        UNIX_TIMESTAMP(NOW(6)) % 1000000,  -- Microsecond sequence
        p_transaction_type,
        p_account_id,
        p_amount,
        p_new_balance,
        0, -- STATUS_SUCCESS
        p_terminal_id,
        1  -- Default node number
    );
    
    COMMIT;
    SET p_status = 0; -- STATUS_SUCCESS
    
    proc_exit: BEGIN END;
END//
DELIMITER ;

-- ============================================================================
-- Migration utilities and data validation
-- ============================================================================

-- Function to convert Enscribe FIXED(2) cents to SQL DECIMAL dollars
DELIMITER //
CREATE FUNCTION enscribe_fixed2_to_decimal(cents_value INT)
RETURNS DECIMAL(12,2)
READS SQL DATA
DETERMINISTIC
BEGIN
    RETURN cents_value / 100.0;
END//

-- Function to convert SQL DECIMAL dollars to Enscribe FIXED(2) cents  
CREATE FUNCTION decimal_to_enscribe_fixed2(dollar_value DECIMAL(12,2))
RETURNS INT
READS SQL DATA
DETERMINISTIC
BEGIN
    RETURN ROUND(dollar_value * 100);
END//
DELIMITER ;

-- ============================================================================
-- Performance optimization and maintenance
-- ============================================================================

-- Partition audit_log by month for performance (if supported)
-- ALTER TABLE audit_log PARTITION BY RANGE (YEAR(transaction_timestamp) * 100 + MONTH(transaction_timestamp));

-- Archive old audit records (example: older than 7 years)
-- CREATE EVENT archive_old_audit_records
-- ON SCHEDULE EVERY 1 MONTH
-- DO
--   DELETE FROM audit_log 
--   WHERE transaction_timestamp < DATE_SUB(NOW(), INTERVAL 7 YEAR);

COMMIT;