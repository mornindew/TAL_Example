-- ATM System Database Schemas for Cloud SQL PostgreSQL
-- This file contains the complete database schema for the microservices architecture

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create schemas for each microservice
CREATE SCHEMA IF NOT EXISTS accounts;
CREATE SCHEMA IF NOT EXISTS transactions;
CREATE SCHEMA IF NOT EXISTS sessions;
CREATE SCHEMA IF NOT EXISTS audit;

-- Set search path to include all schemas
SET search_path TO accounts, transactions, sessions, audit, public;

-- ============================================================================
-- ACCOUNTS SCHEMA
-- ============================================================================

-- Account status enumeration
CREATE TYPE accounts.account_status AS ENUM ('ACTIVE', 'FROZEN', 'LOCKED', 'CLOSED');

-- Account type enumeration  
CREATE TYPE accounts.account_type AS ENUM ('CHECKING', 'SAVINGS', 'BUSINESS');

-- Main accounts table
CREATE TABLE accounts.accounts (
    account_id VARCHAR(8) PRIMARY KEY CHECK (account_id ~ '^ACC-[0-9]{4}$'),
    holder_name VARCHAR(30) NOT NULL,
    account_type accounts.account_type NOT NULL DEFAULT 'CHECKING',
    balance DECIMAL(15,2) NOT NULL DEFAULT 0.00 CHECK (balance >= 0),
    available_balance DECIMAL(15,2) NOT NULL DEFAULT 0.00 CHECK (available_balance >= 0),
    pin_hash VARCHAR(64) NOT NULL, -- bcrypt hash of PIN
    pin_attempts INTEGER NOT NULL DEFAULT 0 CHECK (pin_attempts >= 0 AND pin_attempts <= 3),
    status accounts.account_status NOT NULL DEFAULT 'ACTIVE',
    overdraft_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    wire_transfer_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    international_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    locked_at TIMESTAMP WITH TIME ZONE,
    locked_reason VARCHAR(255),
    
    -- Constraints
    CONSTRAINT balance_consistency CHECK (available_balance <= balance)
);

-- Account balance history for audit trail
CREATE TABLE accounts.balance_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    account_id VARCHAR(8) NOT NULL REFERENCES accounts.accounts(account_id),
    old_balance DECIMAL(15,2) NOT NULL,
    new_balance DECIMAL(15,2) NOT NULL,
    old_available DECIMAL(15,2) NOT NULL,
    new_available DECIMAL(15,2) NOT NULL,
    change_reason VARCHAR(100) NOT NULL,
    transaction_id UUID,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Account locks table for tracking lock history
CREATE TABLE accounts.account_locks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    account_id VARCHAR(8) NOT NULL REFERENCES accounts.accounts(account_id),
    lock_type VARCHAR(50) NOT NULL, -- PIN_FAILURES, FRAUD_DETECTION, MANUAL_LOCK, etc.
    locked_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    unlocked_at TIMESTAMP WITH TIME ZONE,
    locked_by VARCHAR(100),
    unlocked_by VARCHAR(100),
    reason VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- Indexes for accounts schema
CREATE INDEX idx_accounts_status ON accounts.accounts(status);
CREATE INDEX idx_accounts_type ON accounts.accounts(account_type);
CREATE INDEX idx_accounts_updated_at ON accounts.accounts(updated_at);
CREATE INDEX idx_balance_history_account_id ON accounts.balance_history(account_id);
CREATE INDEX idx_balance_history_created_at ON accounts.balance_history(created_at);
CREATE INDEX idx_account_locks_account_id ON accounts.account_locks(account_id);
CREATE INDEX idx_account_locks_active ON accounts.account_locks(is_active) WHERE is_active = TRUE;

-- ============================================================================
-- TRANSACTIONS SCHEMA
-- ============================================================================

-- Transaction type enumeration
CREATE TYPE transactions.transaction_type AS ENUM (
    'WITHDRAWAL', 
    'DEPOSIT', 
    'TRANSFER_DEBIT', 
    'TRANSFER_CREDIT', 
    'BALANCE_INQUIRY'
);

-- Transaction status enumeration
CREATE TYPE transactions.transaction_status AS ENUM ('PENDING', 'SUCCESS', 'FAILED', 'CANCELLED');

-- Main transactions table
CREATE TABLE transactions.transactions (
    transaction_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    transaction_type transactions.transaction_type NOT NULL,
    source_account_id VARCHAR(8) NOT NULL,
    destination_account_id VARCHAR(8),
    amount DECIMAL(15,2) NOT NULL CHECK (amount > 0),
    balance_after DECIMAL(15,2),
    status transactions.transaction_status NOT NULL DEFAULT 'PENDING',
    terminal_id VARCHAR(20) NOT NULL,
    session_id UUID,
    description VARCHAR(255),
    receipt_number VARCHAR(50),
    error_code VARCHAR(20),
    error_message VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- Constraints
    CONSTRAINT valid_transfer CHECK (
        (transaction_type IN ('TRANSFER_DEBIT', 'TRANSFER_CREDIT') AND destination_account_id IS NOT NULL)
        OR (transaction_type NOT IN ('TRANSFER_DEBIT', 'TRANSFER_CREDIT'))
    ),
    CONSTRAINT valid_completion CHECK (
        (status IN ('SUCCESS', 'FAILED', 'CANCELLED') AND completed_at IS NOT NULL)
        OR (status = 'PENDING' AND completed_at IS NULL)
    )
);

-- Transaction limits table
CREATE TABLE transactions.transaction_limits (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    transaction_type transactions.transaction_type NOT NULL,
    account_type accounts.account_type NOT NULL,
    daily_limit DECIMAL(15,2) NOT NULL CHECK (daily_limit > 0),
    per_transaction_limit DECIMAL(15,2) NOT NULL CHECK (per_transaction_limit > 0),
    monthly_limit DECIMAL(15,2),
    effective_from TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    effective_until TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    
    UNIQUE(transaction_type, account_type, effective_from)
);

-- Daily transaction summary for limit checking
CREATE TABLE transactions.daily_transaction_summary (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    account_id VARCHAR(8) NOT NULL,
    transaction_date DATE NOT NULL,
    transaction_type transactions.transaction_type NOT NULL,
    total_amount DECIMAL(15,2) NOT NULL DEFAULT 0.00,
    transaction_count INTEGER NOT NULL DEFAULT 0,
    last_updated TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(account_id, transaction_date, transaction_type)
);

-- Indexes for transactions schema
CREATE INDEX idx_transactions_source_account ON transactions.transactions(source_account_id);
CREATE INDEX idx_transactions_destination_account ON transactions.transactions(destination_account_id);
CREATE INDEX idx_transactions_status ON transactions.transactions(status);
CREATE INDEX idx_transactions_type ON transactions.transactions(transaction_type);
CREATE INDEX idx_transactions_created_at ON transactions.transactions(created_at);
CREATE INDEX idx_transactions_terminal_id ON transactions.transactions(terminal_id);
CREATE INDEX idx_transactions_session_id ON transactions.transactions(session_id);
CREATE INDEX idx_daily_summary_account_date ON transactions.daily_transaction_summary(account_id, transaction_date);
CREATE INDEX idx_transaction_limits_active ON transactions.transaction_limits(is_active) WHERE is_active = TRUE;

-- ============================================================================
-- SESSIONS SCHEMA
-- ============================================================================

-- Session state enumeration
CREATE TYPE sessions.session_state AS ENUM (
    'IDLE',
    'CARD_READ', 
    'PIN_ENTRY',
    'AUTHENTICATED',
    'TRANSACTION_SELECT',
    'TRANSACTION_AMOUNT',
    'TRANSACTION_CONFIRM',
    'RECEIPT',
    'SESSION_END'
);

-- Card type enumeration
CREATE TYPE sessions.card_type AS ENUM ('MAGNETIC', 'EMV_CHIP', 'CONTACTLESS');

-- Main sessions table
CREATE TABLE sessions.sessions (
    session_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    account_id VARCHAR(8) NOT NULL,
    terminal_id VARCHAR(20) NOT NULL,
    state sessions.session_state NOT NULL DEFAULT 'IDLE',
    pin_attempts INTEGER NOT NULL DEFAULT 0 CHECK (pin_attempts >= 0 AND pin_attempts <= 3),
    card_type sessions.card_type,
    card_expiry_month INTEGER CHECK (card_expiry_month >= 1 AND card_expiry_month <= 12),
    card_expiry_year INTEGER CHECK (card_expiry_year >= 2024),
    is_authenticated BOOLEAN NOT NULL DEFAULT FALSE,
    pending_transaction_type transactions.transaction_type,
    pending_amount DECIMAL(15,2),
    pending_destination_account VARCHAR(8),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT (CURRENT_TIMESTAMP + INTERVAL '15 minutes'),
    ended_at TIMESTAMP WITH TIME ZONE,
    end_reason VARCHAR(100),
    
    -- Constraints
    CONSTRAINT valid_pending_amount CHECK (
        (pending_transaction_type IS NOT NULL AND pending_amount IS NOT NULL AND pending_amount > 0)
        OR (pending_transaction_type IS NULL AND pending_amount IS NULL)
    ),
    CONSTRAINT valid_transfer_destination CHECK (
        (pending_transaction_type IN ('TRANSFER_DEBIT', 'TRANSFER_CREDIT') AND pending_destination_account IS NOT NULL)
        OR (pending_transaction_type NOT IN ('TRANSFER_DEBIT', 'TRANSFER_CREDIT') OR pending_transaction_type IS NULL)
    )
);

-- Session events for detailed audit trail
CREATE TABLE sessions.session_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES sessions.sessions(session_id),
    event_type VARCHAR(50) NOT NULL,
    old_state sessions.session_state,
    new_state sessions.session_state,
    event_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Active sessions view for monitoring
CREATE VIEW sessions.active_sessions AS
SELECT 
    session_id,
    account_id,
    terminal_id,
    state,
    is_authenticated,
    created_at,
    last_activity,
    expires_at,
    EXTRACT(EPOCH FROM (expires_at - CURRENT_TIMESTAMP)) AS seconds_until_expiry
FROM sessions.sessions
WHERE ended_at IS NULL 
  AND expires_at > CURRENT_TIMESTAMP;

-- Indexes for sessions schema
CREATE INDEX idx_sessions_account_id ON sessions.sessions(account_id);
CREATE INDEX idx_sessions_terminal_id ON sessions.sessions(terminal_id);
CREATE INDEX idx_sessions_state ON sessions.sessions(state);
CREATE INDEX idx_sessions_active ON sessions.sessions(ended_at) WHERE ended_at IS NULL;
CREATE INDEX idx_sessions_expires_at ON sessions.sessions(expires_at);
CREATE INDEX idx_sessions_last_activity ON sessions.sessions(last_activity);
CREATE INDEX idx_session_events_session_id ON sessions.session_events(session_id);
CREATE INDEX idx_session_events_created_at ON sessions.session_events(created_at);

-- ============================================================================
-- AUDIT SCHEMA
-- ============================================================================

-- Event type enumeration
CREATE TYPE audit.event_type AS ENUM ('TRANSACTION', 'SESSION', 'AUTHENTICATION', 'SECURITY', 'SYSTEM');

-- Severity enumeration
CREATE TYPE audit.severity_level AS ENUM ('INFO', 'WARN', 'ERROR', 'CRITICAL');

-- Security event type enumeration
CREATE TYPE audit.security_event_type AS ENUM (
    'PIN_FAILURE',
    'ACCOUNT_LOCKED', 
    'UNAUTHORIZED_ACCESS',
    'FRAUD_DETECTION',
    'SYSTEM_BREACH'
);

-- Main audit events table
CREATE TABLE audit.audit_events (
    event_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type audit.event_type NOT NULL,
    severity audit.severity_level NOT NULL,
    message TEXT NOT NULL,
    account_id VARCHAR(8),
    session_id UUID,
    transaction_id UUID,
    terminal_id VARCHAR(20),
    user_id VARCHAR(100),
    node_id VARCHAR(50),
    process_id VARCHAR(50),
    ip_address INET,
    user_agent TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Transaction audit table (detailed financial audit)
CREATE TABLE audit.transaction_audits (
    audit_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    transaction_id UUID NOT NULL,
    transaction_type transactions.transaction_type NOT NULL,
    source_account_id VARCHAR(8) NOT NULL,
    destination_account_id VARCHAR(8),
    amount DECIMAL(15,2) NOT NULL,
    balance_before DECIMAL(15,2),
    balance_after DECIMAL(15,2),
    status transactions.transaction_status NOT NULL,
    terminal_id VARCHAR(20) NOT NULL,
    session_id UUID,
    node_id VARCHAR(50),
    error_code VARCHAR(20),
    error_message VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Security events table
CREATE TABLE audit.security_events (
    event_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type audit.security_event_type NOT NULL,
    severity audit.severity_level NOT NULL,
    description TEXT NOT NULL,
    account_id VARCHAR(8),
    terminal_id VARCHAR(20),
    session_id UUID,
    ip_address INET,
    user_agent TEXT,
    resolved BOOLEAN NOT NULL DEFAULT FALSE,
    resolved_at TIMESTAMP WITH TIME ZONE,
    resolved_by VARCHAR(100),
    additional_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Compliance reports table
CREATE TABLE audit.compliance_reports (
    report_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_type VARCHAR(20) NOT NULL CHECK (report_type IN ('DAILY', 'WEEKLY', 'MONTHLY', 'QUARTERLY', 'ANNUAL')),
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    generated_by VARCHAR(100),
    total_transactions BIGINT NOT NULL DEFAULT 0,
    total_amount DECIMAL(20,2) NOT NULL DEFAULT 0.00,
    successful_transactions BIGINT NOT NULL DEFAULT 0,
    failed_transactions BIGINT NOT NULL DEFAULT 0,
    security_events BIGINT NOT NULL DEFAULT 0,
    critical_events BIGINT NOT NULL DEFAULT 0,
    report_data JSONB,
    file_path VARCHAR(500),
    
    UNIQUE(report_type, period_start, period_end)
);

-- Indexes for audit schema
CREATE INDEX idx_audit_events_type ON audit.audit_events(event_type);
CREATE INDEX idx_audit_events_severity ON audit.audit_events(severity);
CREATE INDEX idx_audit_events_account_id ON audit.audit_events(account_id);
CREATE INDEX idx_audit_events_session_id ON audit.audit_events(session_id);
CREATE INDEX idx_audit_events_transaction_id ON audit.audit_events(transaction_id);
CREATE INDEX idx_audit_events_created_at ON audit.audit_events(created_at);
CREATE INDEX idx_audit_events_terminal_id ON audit.audit_events(terminal_id);

CREATE INDEX idx_transaction_audits_transaction_id ON audit.transaction_audits(transaction_id);
CREATE INDEX idx_transaction_audits_account_id ON audit.transaction_audits(source_account_id);
CREATE INDEX idx_transaction_audits_created_at ON audit.transaction_audits(created_at);
CREATE INDEX idx_transaction_audits_type ON audit.transaction_audits(transaction_type);

CREATE INDEX idx_security_events_type ON audit.security_events(event_type);
CREATE INDEX idx_security_events_severity ON audit.security_events(severity);
CREATE INDEX idx_security_events_account_id ON audit.security_events(account_id);
CREATE INDEX idx_security_events_resolved ON audit.security_events(resolved);
CREATE INDEX idx_security_events_created_at ON audit.security_events(created_at);

CREATE INDEX idx_compliance_reports_type_period ON audit.compliance_reports(report_type, period_start, period_end);

-- ============================================================================
-- TRIGGERS AND FUNCTIONS
-- ============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for accounts table
CREATE TRIGGER update_accounts_updated_at 
    BEFORE UPDATE ON accounts.accounts 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to log balance changes
CREATE OR REPLACE FUNCTION log_balance_change()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.balance != NEW.balance OR OLD.available_balance != NEW.available_balance THEN
        INSERT INTO accounts.balance_history (
            account_id, 
            old_balance, 
            new_balance, 
            old_available, 
            new_available, 
            change_reason
        ) VALUES (
            NEW.account_id,
            OLD.balance,
            NEW.balance,
            OLD.available_balance,
            NEW.available_balance,
            'ACCOUNT_UPDATE'
        );
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for balance change logging
CREATE TRIGGER log_account_balance_changes
    AFTER UPDATE ON accounts.accounts
    FOR EACH ROW EXECUTE FUNCTION log_balance_change();

-- Function to update session last_activity
CREATE OR REPLACE FUNCTION update_session_activity()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_activity = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for session activity updates
CREATE TRIGGER update_sessions_activity
    BEFORE UPDATE ON sessions.sessions
    FOR EACH ROW EXECUTE FUNCTION update_session_activity();

-- Function to log session state changes
CREATE OR REPLACE FUNCTION log_session_state_change()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.state != NEW.state THEN
        INSERT INTO sessions.session_events (
            session_id,
            event_type,
            old_state,
            new_state,
            event_data
        ) VALUES (
            NEW.session_id,
            'STATE_CHANGE',
            OLD.state,
            NEW.state,
            jsonb_build_object(
                'terminal_id', NEW.terminal_id,
                'account_id', NEW.account_id,
                'timestamp', CURRENT_TIMESTAMP
            )
        );
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for session state change logging
CREATE TRIGGER log_session_state_changes
    AFTER UPDATE ON sessions.sessions
    FOR EACH ROW EXECUTE FUNCTION log_session_state_change();

-- ============================================================================
-- INITIAL DATA
-- ============================================================================

-- Insert default transaction limits
INSERT INTO transactions.transaction_limits (transaction_type, account_type, daily_limit, per_transaction_limit, monthly_limit) VALUES
('WITHDRAWAL', 'CHECKING', 1000.00, 1000.00, 30000.00),
('WITHDRAWAL', 'SAVINGS', 500.00, 500.00, 15000.00),
('WITHDRAWAL', 'BUSINESS', 5000.00, 2000.00, 150000.00),
('DEPOSIT', 'CHECKING', 50000.00, 50000.00, 1500000.00),
('DEPOSIT', 'SAVINGS', 50000.00, 50000.00, 1500000.00),
('DEPOSIT', 'BUSINESS', 100000.00, 100000.00, 3000000.00),
('TRANSFER_DEBIT', 'CHECKING', 25000.00, 25000.00, 750000.00),
('TRANSFER_DEBIT', 'SAVINGS', 10000.00, 10000.00, 300000.00),
('TRANSFER_DEBIT', 'BUSINESS', 100000.00, 50000.00, 3000000.00);

-- Insert demo accounts (matching original TAL data)
INSERT INTO accounts.accounts (account_id, holder_name, account_type, balance, available_balance, pin_hash) VALUES
('ACC-1004', 'John K. Martinez', 'CHECKING', 4820.00, 4820.00, '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6hsxq5S/kS'), -- PIN: 1234
('ACC-2081', 'Sarah L. Chen', 'SAVINGS', 12350.00, 12350.00, '$2b$12$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi'), -- PIN: 5678
('ACC-5530', 'Demo Corp LLC', 'BUSINESS', 98210.00, 98210.00, '$2b$12$ozGkPqx8JnhYjHq8xZg5.eN8VuBrNhGzQOZnPqx8JnhYjHq8xZg5.e'); -- PIN: 9999

-- ============================================================================
-- VIEWS FOR REPORTING
-- ============================================================================

-- Daily transaction summary view
CREATE VIEW transactions.daily_transaction_report AS
SELECT 
    transaction_date,
    transaction_type,
    COUNT(*) as transaction_count,
    SUM(amount) as total_amount,
    AVG(amount) as average_amount,
    COUNT(CASE WHEN status = 'SUCCESS' THEN 1 END) as successful_count,
    COUNT(CASE WHEN status = 'FAILED' THEN 1 END) as failed_count
FROM (
    SELECT 
        DATE(created_at) as transaction_date,
        transaction_type,
        amount,
        status
    FROM transactions.transactions
) t
GROUP BY transaction_date, transaction_type
ORDER BY transaction_date DESC, transaction_type;

-- Account activity summary view
CREATE VIEW accounts.account_activity_summary AS
SELECT 
    a.account_id,
    a.holder_name,
    a.account_type,
    a.balance,
    a.status,
    COUNT(t.transaction_id) as total_transactions,
    COALESCE(SUM(CASE WHEN t.transaction_type = 'WITHDRAWAL' THEN t.amount END), 0) as total_withdrawals,
    COALESCE(SUM(CASE WHEN t.transaction_type = 'DEPOSIT' THEN t.amount END), 0) as total_deposits,
    MAX(t.created_at) as last_transaction_date
FROM accounts.accounts a
LEFT JOIN transactions.transactions t ON a.account_id = t.source_account_id
GROUP BY a.account_id, a.holder_name, a.account_type, a.balance, a.status;

-- Security events summary view
CREATE VIEW audit.security_summary AS
SELECT 
    DATE(created_at) as event_date,
    event_type,
    severity,
    COUNT(*) as event_count,
    COUNT(CASE WHEN resolved = TRUE THEN 1 END) as resolved_count,
    COUNT(CASE WHEN resolved = FALSE THEN 1 END) as unresolved_count
FROM audit.security_events
GROUP BY DATE(created_at), event_type, severity
ORDER BY event_date DESC, severity DESC;

-- Grant permissions (adjust as needed for your environment)
-- GRANT USAGE ON SCHEMA accounts TO atm_account_service;
-- GRANT USAGE ON SCHEMA transactions TO atm_transaction_service;
-- GRANT USAGE ON SCHEMA sessions TO atm_session_service;
-- GRANT USAGE ON SCHEMA audit TO atm_audit_service;