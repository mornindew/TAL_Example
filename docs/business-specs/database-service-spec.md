# Database Service Specification

## Overview
The Database Service encapsulates all Enscribe database access operations extracted from DBACCESS.TAL. This service provides CRUD operations for account records and audit logging while maintaining data consistency and transaction integrity.

## Data Structures

### account_rec Structure
```
account_rec (80 bytes total) {
  acct_id[8]           // 8-byte ASCII account identifier (PRIMARY KEY)
  holder_name[30]      // Cardholder name, space-padded
  acct_type[10]        // Account type: "CHECKING", "SAVINGS", "BUSINESS"
  balance              // Current ledger balance (FIXED(2) scaled by 100)
  available_bal        // Available balance after holds (FIXED(2))
  pin_block[8]         // 8-byte ISO-0 PIN block (HSM-encrypted)
  pin_attempts         // Failed PIN attempt counter (0-3)
  acct_status          // 0=ACTIVE, 1=FROZEN, 2=LOCKED, 3=CLOSED
  acct_flags           // Bit field: b0=overdraft, b1=wire, b2=intl
  filler               // Padding to word boundary
}
```

### audit_rec Structure
```
audit_rec (64 bytes total) {
  julian_ts            // JULIANTIMESTAMP at transaction time (PRIMARY KEY part 1)
  seq_num              // Per-second sequence number (PRIMARY KEY part 2)
  txn_type             // TXN_* transaction type code
  src_acct_id[8]       // Source account ID
  dst_acct_id[8]       // Destination account ID (transfers only)
  txn_amount           // Transaction amount (FIXED(2))
  balance_after        // Account balance after transaction (FIXED(2))
  txn_status           // STATUS_* result code
  terminal_id          // ATM terminal identifier
  node_number          // NonStop node number
  filler[2]            // Padding to 64-byte boundary
}
```

### session_rec Structure
```
session_rec (48 bytes total) {
  acct_id[8]           // Authenticated account ID
  session_state        // STATE_* current session state
  pin_attempts         // Failed PIN attempts this session
  tmf_tag              // TMF transaction tag
  pending_amount       // Staged transaction amount (FIXED(2))
  xfer_dest[8]         // Transfer destination account ID
  session_start_ts     // Session start timestamp
  terminal_id          // ATM terminal number
  session_flags        // Session attribute bit field
}
```

## Database Operations

### Account Operations

#### READ_ACCOUNT_RECORD
- **Purpose**: Read account record without locking
- **Parameters**: 
  - acct_id (8-byte account key)
  - .rec (output account_rec structure)
  - .status (output status code)
- **Implementation**:
  - KEYPOSITION to locate exact key match
  - READ to retrieve record data
- **Usage**: Balance inquiries, PIN verification
- **Concurrency**: Multiple concurrent reads allowed
- **Error Codes**: STATUS_ERR_NOT_FOUND, STATUS_ERR_FILE_IO

#### READ_ACCOUNT_FOR_UPDATE
- **Purpose**: Read account record with exclusive lock for update
- **Parameters**: Same as READ_ACCOUNT_RECORD
- **Implementation**:
  - KEYPOSITION to locate key
  - LOCKREAD to read with exclusive lock
- **Usage**: All mutating operations (debit, credit, transfer)
- **Concurrency**: Blocks other updates until TMF commit/abort
- **Lock Duration**: Held until TMF transaction completes
- **Error Codes**: STATUS_ERR_NOT_FOUND, STATUS_ERR_FILE_IO

#### UPDATE_ACCOUNT_RECORD
- **Purpose**: Write modified account record back to database
- **Parameters**:
  - .rec (input modified account_rec)
  - .status (output status code)
- **Prerequisites**: Must follow READ_ACCOUNT_FOR_UPDATE in same TMF transaction
- **Implementation**: WRITEUPDATE to modify record in place
- **Atomicity**: Changes committed only on TMF transaction commit
- **Error Codes**: STATUS_ERR_FILE_IO

### Audit Operations

#### WRITE_AUDIT_RECORD
- **Purpose**: Append audit record to audit log
- **Parameters**:
  - .arec (input populated audit_rec)
  - .status (output status code)
- **Implementation**: WRITE to append record to key-sequenced file
- **Timing**: Called within TMF transaction for consistency
- **Key Generation**: julian_ts + seq_num ensures uniqueness
- **Error Codes**: STATUS_ERR_FILE_IO

#### BUILD_AUDIT_REC
- **Purpose**: Construct audit record from transaction details
- **Parameters**:
  - txn_type (TXN_* transaction type)
  - src_acct (source account ID)
  - dst_acct (destination account ID, zeros if N/A)
  - txn_amount (transaction amount)
  - bal_after (balance after transaction)
  - txn_status (STATUS_* result code)
  - .arec (output populated audit_rec)
- **Implementation**:
  - JULIANTIMESTAMP for precise timing
  - Process-global terminal_id and node_number
  - Automatic sequence number generation
- **Usage**: Called before WRITE_AUDIT_RECORD

## Enscribe File Specifications

### ACCOUNTS File
- **File Name**: $DATA1.ATMSYS.ACCOUNTS
- **File Type**: Key-sequenced Enscribe file
- **Primary Key**: acct_id (8 bytes, ASCII)
- **Record Length**: 80 bytes fixed
- **Key Length**: 8 bytes (ACCT_FILE_KEYLEN)
- **Access Pattern**: Random access by account ID
- **Concurrency**: Shared read access, exclusive write locks
- **Backup**: Regular Enscribe backup procedures

### AUDITLOG File
- **File Name**: $DATA1.ATMSYS.AUDITLOG
- **File Type**: Key-sequenced Enscribe file
- **Primary Key**: julian_ts (8 bytes) + seq_num (4 bytes)
- **Record Length**: 64 bytes fixed
- **Key Length**: 12 bytes (AUDIT_FILE_KEYLEN)
- **Access Pattern**: Sequential append, chronological reads
- **Retention**: Regulatory compliance requirements
- **Archival**: Periodic archive to secondary storage

### File Management

#### OPEN_ACCOUNT_DB
- **Purpose**: Initialize database connections at process startup
- **Implementation**:
  - FILE_OPEN_ for ACCOUNTS file (shared access)
  - FILE_OPEN_ for AUDITLOG file (shared access)
  - Set process-global file numbers
- **Error Handling**: Returns STATUS_ERR_FILE_IO on failure
- **Retry Logic**: Process restart required on open failure

#### CLOSE_ACCOUNT_DB
- **Purpose**: Clean shutdown of database connections
- **Implementation**:
  - FILE_CLOSE_ for all open files
  - Clear process-global file numbers
- **Usage**: Called at process termination

## Data Consistency Patterns

### ACID Properties

#### Atomicity
- All database operations within TMF transaction boundaries
- Either all changes commit or all rollback
- No partial updates visible to other processes

#### Consistency
- Business rules enforced before database writes
- Referential integrity maintained across related records
- Account balance consistency with transaction history

#### Isolation
- Record-level locking prevents concurrent modifications
- Read operations see consistent point-in-time snapshots
- No dirty reads or phantom reads

#### Durability
- TMF ensures committed changes survive system failures
- Enscribe file system provides crash recovery
- Audit trail preserves transaction history

### Transaction Patterns

#### Read-Lock-Update Pattern
```
1. BEGIN_TMF_TRANSACTION
2. READ_ACCOUNT_FOR_UPDATE (acquires lock)
3. Validate business rules
4. Modify record fields
5. UPDATE_ACCOUNT_RECORD
6. WRITE_AUDIT_RECORD
7. COMMIT_TMF_TRANSACTION (releases lock)
```

#### Error Recovery Pattern
```
IF any_database_operation_fails THEN
  CALL ABORT_TMF_TRANSACTION
  RETURN error_status
END
```

## Performance Considerations

### Indexing Strategy
- Primary key indexes on account_id and audit timestamp
- No secondary indexes to minimize update overhead
- Key-sequenced files provide efficient keyed access

### Locking Granularity
- Record-level locks minimize contention
- Short lock duration (within single transaction)
- No table-level or file-level locking

### Scalability Patterns
- Horizontal partitioning by account ID ranges
- Read replicas for balance inquiry workloads
- Archive old audit records to manage file growth

### Caching Considerations
- No application-level caching (Enscribe provides file caching)
- Fresh reads for all balance inquiries
- Cache invalidation not required

## Security and Compliance

### Data Protection
- PIN blocks encrypted using HSM in production
- Account data encrypted at rest (Enscribe file encryption)
- Audit trail immutable and tamper-evident

### Access Control
- Database access restricted to authorized ATM processes
- Guardian security controls file access permissions
- Process-level authentication required

### Regulatory Compliance
- Complete audit trail for all transactions
- Retention policies for financial records
- Backup and recovery procedures documented

## Migration Considerations

### Legacy Compatibility
- Preserve existing Enscribe file formats
- Maintain backward compatibility during transition
- Gradual migration using Strangler Fig pattern

### Cloud Migration Strategy
- Extract database operations into microservice
- Implement database abstraction layer
- Support both Enscribe and cloud databases during transition

### Data Synchronization
- Event-driven synchronization between legacy and cloud
- Eventual consistency patterns for read replicas
- Conflict resolution for concurrent updates