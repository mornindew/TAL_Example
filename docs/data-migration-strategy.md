# Data Migration Strategy: Enscribe to Cloud Database

## Executive Summary

This document outlines the comprehensive strategy for migrating data from NonStop Enscribe key-sequenced files to a cloud-native relational database system. The migration will transform the existing ATM transaction processing system's data layer from Enscribe file-based storage to Cloud SQL, enabling modern scalability, backup, and analytics capabilities while maintaining ACID transaction guarantees.

**Key Objectives:**
- Migrate 3 core Enscribe files (ACCOUNTS, AUDITLOG, SESSIONS) to relational tables
- Preserve data integrity and business logic constraints
- Minimize downtime during cutover
- Enable real-time synchronization during transition period
- Establish comprehensive data validation and rollback procedures

## Enscribe File Structure Analysis

### ACCOUNTS File ($DATA1.ATMSYS.ACCOUNTS)
**File Type:** Key-sequenced (K)
**Key:** 8-byte account_id (bytes 0-7)
**Record Length:** 80 bytes
**Structure:** account_rec

```
STRUCT account_rec:
  acct_id[8]        - Primary key, ASCII account identifier
  holder_name[30]   - Cardholder name, space-padded
  acct_type[10]     - Account type: CHECKING/SAVINGS/BUSINESS
  balance           - FIXED(2) current ledger balance (scaled by 100)
  available_bal     - FIXED(2) available balance after holds
  pin_block[8]      - ISO-0 PIN block (HSM-encrypted)
  pin_attempts      - Failed PIN attempt counter (0-3)
  acct_status       - Status: 0=ACTIVE, 1=FROZEN, 2=LOCKED, 3=CLOSED
  acct_flags        - Bit field: overdraft/wire/international flags
  filler            - Padding to word boundary
```

**Business Rules:**
- Unique account_id constraint
- Balance precision to cents (FIXED(2) = scaled INT(4))
- PIN attempt lockout at 3 failures
- Available balance <= ledger balance

### AUDITLOG File ($DATA1.ATMSYS.AUDITLOG)
**File Type:** Key-sequenced (K)
**Key:** 12-byte composite (julian_ts[8] + seq_num[4])
**Record Length:** 64 bytes
**Structure:** audit_rec

```
STRUCT audit_rec:
  julian_ts         - INT(4) JULIANTIMESTAMP (microseconds since J2000)
  seq_num           - Per-second sequence number for uniqueness
  txn_type          - Transaction type (TXN_WITHDRAWAL, TXN_DEPOSIT, etc.)
  src_acct_id[8]    - Source account ID
  dst_acct_id[8]    - Destination account ID (transfers only)
  txn_amount        - FIXED(2) transaction amount
  balance_after     - FIXED(2) account balance after transaction
  txn_status        - STATUS_* result code
  terminal_id       - Physical ATM terminal identifier
  node_number       - NonStop node number
  filler[2]         - Padding
```

**Characteristics:**
- Append-only audit trail
- Composite key ensures chronological ordering
- 90-day retention policy
- High volume (thousands of records per day)

### SESSIONS File (In-Memory)
**Structure:** session_rec (48 bytes)
**Usage:** Active ATM session state

```
STRUCT session_rec:
  acct_id[8]        - Authenticated account ID
  session_state     - Current ATM state (STATE_* literals)
  pin_attempts      - Failed PIN attempts this session
  tmf_tag           - TMF transaction tag
  pending_amount    - FIXED(2) staged transaction amount
  xfer_dest[8]      - Transfer destination account ID
  session_start_ts  - INT(4) session start timestamp
  terminal_id       - ATM terminal number
  session_flags     - Session attribute bit field
```

## Target Cloud Database Schema

### Normalized Relational Design

#### accounts Table
```sql
CREATE TABLE accounts (
    account_id VARCHAR(8) PRIMARY KEY,
    holder_name VARCHAR(30) NOT NULL,
    account_type ENUM('CHECKING', 'SAVINGS', 'BUSINESS') NOT NULL,
    balance_cents BIGINT NOT NULL DEFAULT 0,
    available_balance_cents BIGINT NOT NULL DEFAULT 0,
    pin_hash VARCHAR(64) NOT NULL,  -- Migrated from pin_block
    pin_attempts TINYINT NOT NULL DEFAULT 0,
    account_status ENUM('ACTIVE', 'FROZEN', 'LOCKED', 'CLOSED') NOT NULL DEFAULT 'ACTIVE',
    overdraft_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    wire_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    international_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_balance_positive CHECK (balance_cents >= 0),
    CONSTRAINT chk_available_le_balance CHECK (available_balance_cents <= balance_cents),
    CONSTRAINT chk_pin_attempts_range CHECK (pin_attempts BETWEEN 0 AND 3),
    
    INDEX idx_account_type (account_type),
    INDEX idx_account_status (account_status),
    INDEX idx_holder_name (holder_name)
);
```

#### audit_log Table
```sql
CREATE TABLE audit_log (
    audit_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    transaction_timestamp TIMESTAMP(6) NOT NULL,
    sequence_number INT NOT NULL,
    transaction_type ENUM('WITHDRAWAL', 'DEPOSIT', 'TRANSFER_DR', 'TRANSFER_CR', 'BALANCE_INQ', 'SESSION_START', 'SESSION_END') NOT NULL,
    source_account_id VARCHAR(8) NOT NULL,
    destination_account_id VARCHAR(8) NULL,
    transaction_amount_cents BIGINT NOT NULL,
    balance_after_cents BIGINT NOT NULL,
    transaction_status VARCHAR(20) NOT NULL,
    terminal_id INT NOT NULL,
    node_number INT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (source_account_id) REFERENCES accounts(account_id),
    FOREIGN KEY (destination_account_id) REFERENCES accounts(account_id),
    
    UNIQUE KEY uk_timestamp_sequence (transaction_timestamp, sequence_number),
    INDEX idx_source_account (source_account_id),
    INDEX idx_destination_account (destination_account_id),
    INDEX idx_transaction_type (transaction_type),
    INDEX idx_terminal_id (terminal_id),
    INDEX idx_timestamp (transaction_timestamp)
);
```

#### sessions Table
```sql
CREATE TABLE sessions (
    session_id VARCHAR(36) PRIMARY KEY,  -- UUID
    account_id VARCHAR(8) NOT NULL,
    session_state ENUM('IDLE', 'CARD_READ', 'PIN_ENTRY', 'AUTHED', 'TXN_SELECT', 'TXN_AMOUNT', 'TXN_CONFIRM', 'RECEIPT', 'SESSION_END') NOT NULL,
    pin_attempts TINYINT NOT NULL DEFAULT 0,
    pending_amount_cents BIGINT NULL,
    transfer_destination_account VARCHAR(8) NULL,
    session_start_timestamp TIMESTAMP(6) NOT NULL,
    terminal_id INT NOT NULL,
    session_flags INT NOT NULL DEFAULT 0,
    last_activity TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (account_id) REFERENCES accounts(account_id),
    FOREIGN KEY (transfer_destination_account) REFERENCES accounts(account_id),
    
    INDEX idx_account_id (account_id),
    INDEX idx_terminal_id (terminal_id),
    INDEX idx_session_state (session_state),
    INDEX idx_last_activity (last_activity)
);
```

## ETL Pipeline Design

### Extract Phase

#### Enscribe Data Extraction Tool
```python
class EnscribeExtractor:
    def __init__(self, connection_string):
        self.conn = NonStopConnection(connection_string)
    
    def extract_accounts(self, batch_size=1000):
        """Extract account records in batches"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM $DATA1.ATMSYS.ACCOUNTS ORDER BY acct_id")
        
        while True:
            batch = cursor.fetchmany(batch_size)
            if not batch:
                break
            yield self.parse_account_records(batch)
    
    def extract_audit_log(self, start_timestamp, end_timestamp):
        """Extract audit records by timestamp range"""
        # Implementation for incremental extraction
        pass
```

### Transform Phase

#### Data Type Conversions
- **FIXED(2) → BIGINT:** Convert scaled integers (cents) to native BIGINT
- **Julian Timestamp → TIMESTAMP:** Convert NonStop JULIANTIMESTAMP to ISO timestamp
- **String Padding → VARCHAR:** Trim space-padded strings
- **Bit Fields → Boolean:** Extract individual flags from bit fields
- **PIN Block → Hash:** Re-encrypt PIN blocks using cloud-native hashing

#### Data Validation Rules
```python
class DataValidator:
    def validate_account(self, record):
        validations = [
            self.validate_account_id_format(record.account_id),
            self.validate_balance_precision(record.balance_cents),
            self.validate_account_type(record.account_type),
            self.validate_pin_attempts_range(record.pin_attempts)
        ]
        return all(validations)
    
    def validate_audit_record(self, record):
        # Audit-specific validations
        pass
```

### Load Phase

#### Batch Loading Strategy
- **Accounts:** Bulk INSERT with ON DUPLICATE KEY UPDATE for idempotency
- **Audit Log:** Append-only INSERT with duplicate detection
- **Sessions:** REPLACE INTO for active session state

#### Error Handling
- Dead letter queue for failed records
- Detailed logging with record-level error tracking
- Automatic retry with exponential backoff
- Data quality metrics and alerting

## Migration Phases

### Phase 1: Infrastructure Setup (Weeks 1-2)
**Objectives:**
- Provision Cloud SQL instance with appropriate sizing
- Set up VPC connectivity between NonStop and cloud
- Deploy ETL pipeline infrastructure
- Establish monitoring and alerting

**Deliverables:**
- Cloud SQL instance configured with target schema
- ETL pipeline deployed and tested with sample data
- Monitoring dashboards operational
- Security controls implemented (encryption, access controls)

### Phase 2: Historical Data Migration (Weeks 3-4)
**Objectives:**
- Migrate complete ACCOUNTS file (historical data)
- Migrate AUDITLOG file (90-day retention window)
- Validate data integrity and completeness
- Performance testing of cloud database

**Approach:**
- Full extraction during maintenance window
- Parallel processing for large audit log
- Comprehensive data validation
- Performance benchmarking

### Phase 3: Dual-Write Implementation (Weeks 5-6)
**Objectives:**
- Implement dual-write pattern in ATM application
- Real-time synchronization of new transactions
- Monitor data consistency between systems
- Prepare for cutover

**Implementation:**
```tal
PROC DUAL_WRITE_ACCOUNT_UPDATE(.rec, .status);
  ! Write to Enscribe (existing)
  CALL UPDATE_ACCOUNT_RECORD(.rec, enscribe_status);
  
  ! Write to Cloud SQL (new)
  CALL CLOUD_SQL_UPDATE_ACCOUNT(.rec, cloud_status);
  
  ! Handle inconsistency
  IF enscribe_status <> cloud_status THEN
    CALL LOG_DUAL_WRITE_ERROR(.rec, enscribe_status, cloud_status);
  END;
END;
```

### Phase 4: Cutover and Validation (Week 7)
**Objectives:**
- Switch read operations to Cloud SQL
- Disable Enscribe writes
- Comprehensive system testing
- Performance validation

**Cutover Process:**
1. Maintenance window announcement
2. Stop new ATM transactions
3. Final data synchronization
4. Switch application configuration
5. Resume operations on Cloud SQL
6. Monitor system performance

## Data Validation Strategy

### Pre-Migration Validation
- **Record Counts:** Verify total record counts match between source and target
- **Checksum Validation:** Generate checksums for critical fields
- **Business Rule Validation:** Verify all constraints are properly enforced
- **Sample Data Verification:** Manual spot-checking of converted records

### Post-Migration Validation
- **Referential Integrity:** Verify all foreign key relationships
- **Data Type Accuracy:** Confirm proper conversion of FIXED(2) and timestamps
- **Business Logic Testing:** Execute test transactions to verify behavior
- **Performance Benchmarking:** Compare query performance against requirements

### Ongoing Monitoring
```sql
-- Daily data quality checks
SELECT 
    COUNT(*) as total_accounts,
    SUM(CASE WHEN balance_cents < 0 THEN 1 ELSE 0 END) as negative_balances,
    SUM(CASE WHEN available_balance_cents > balance_cents THEN 1 ELSE 0 END) as invalid_available
FROM accounts;

-- Audit log completeness check
SELECT 
    DATE(transaction_timestamp) as audit_date,
    COUNT(*) as transaction_count,
    COUNT(DISTINCT source_account_id) as unique_accounts
FROM audit_log 
WHERE transaction_timestamp >= CURDATE() - INTERVAL 1 DAY
GROUP BY DATE(transaction_timestamp);
```

## Risk Assessment

### High-Risk Areas
1. **Data Loss During Migration**
   - *Mitigation:* Complete backup before migration, dual-write validation
   
2. **Extended Downtime**
   - *Mitigation:* Phased approach with dual-write, comprehensive testing
   
3. **Performance Degradation**
   - *Mitigation:* Load testing, proper indexing, connection pooling
   
4. **PIN Security Compromise**
   - *Mitigation:* Secure key management, HSM integration for re-encryption

### Medium-Risk Areas
1. **Data Type Conversion Errors**
   - *Mitigation:* Extensive validation, automated testing
   
2. **Referential Integrity Issues**
   - *Mitigation:* Foreign key constraints, data validation scripts

### Rollback Strategy
- Maintain Enscribe files as backup during stabilization period
- Automated rollback scripts to restore Enscribe operations
- Data synchronization tools to backfill any missed transactions

## Implementation Timeline

| Week | Phase | Activities | Deliverables |
|------|-------|------------|--------------|
| 1-2 | Infrastructure | Cloud SQL setup, ETL development | Working ETL pipeline |
| 3-4 | Historical Migration | Full data migration, validation | Migrated historical data |
| 5-6 | Dual-Write | Application changes, sync testing | Dual-write implementation |
| 7 | Cutover | Production switch, validation | Live Cloud SQL system |
| 8 | Stabilization | Monitoring, optimization | Performance tuning |

**Success Criteria:**
- Zero data loss during migration
- < 4 hour total downtime
- Query performance within 10% of Enscribe baseline
- All business rules properly enforced in cloud schema
- Comprehensive audit trail maintained

**Go/No-Go Decision Points:**
- Week 2: Infrastructure readiness
- Week 4: Historical data validation complete
- Week 6: Dual-write stability confirmed
- Week 7: Cutover readiness assessment