# DBACCESS Functional Requirements

## Overview
DBACCESS.TAL provides the Enscribe database access layer with keyed read/write/update operations against ACCOUNTS and AUDITLOG key-sequenced files.

## Business Logic

### Enscribe File Operations
- Manages key-sequenced file access for ACCOUNTS and AUDITLOG
- Provides shared file access for multiple ATM server processes
- Handles file open/close lifecycle management
- Abstracts Enscribe-specific operations behind standard interface

### Key-Sequenced File Access
- ACCOUNTS file: keyed by 8-byte account ID
- AUDITLOG file: keyed by julian_timestamp + sequence_number
- Exact key positioning for record retrieval
- Sequential write operations for audit log

### Record Locking Strategy
- READ_ACCOUNT_RECORD: shared read access (no lock)
- READ_ACCOUNT_FOR_UPDATE: exclusive lock for updates
- LOCKREAD ensures record-level locking within TMF transactions
- Lock release via WRITEUPDATE or transaction abort

### Audit Log Management
- Append-only audit log with time-based keys
- Audit records written within TMF transactions
- Automatic rollback of audit writes on transaction abort
- Sequential key generation for audit trail integrity

## Procedures

### OPEN_ACCOUNT_DB
**Purpose**: Opens Enscribe files for database operations
**Business Logic**:
- Opens ACCOUNTS file with shared read/write access
- Opens AUDITLOG file with shared read/write access
- Validates file accessibility before proceeding
- Sets process-global file handles for subsequent operations

**File Access Patterns**:
- Shared access allows multiple ATM processes
- Synchronous I/O for consistent operations
- Error handling for file unavailability

**Initialization Requirements**:
- Must be called once at process startup
- Required before any other database operations
- Failure prevents ATM server operation

### CLOSE_ACCOUNT_DB
**Purpose**: Closes all open Enscribe files
**Business Logic**:
- Closes ACCOUNTS and AUDITLOG files
- Called at process shutdown
- Ensures clean resource cleanup
- Resets file open status flags

### READ_ACCOUNT_RECORD
**Purpose**: Performs keyed read of account record
**Business Logic**:
- Positions to exact account ID key match
- Reads account record without locking
- Used for balance inquiries and account validation
- Returns account data structure on success

**Key Positioning**:
- KEYPOSITION with exact match (approximate = 0)
- Primary key lookup on account_id field
- Error handling for key not found

**Use Cases**:
- Account existence validation
- Balance inquiry operations
- Read-only account data access

### READ_ACCOUNT_FOR_UPDATE
**Purpose**: Keyed read with exclusive record lock
**Business Logic**:
- Positions to exact account ID key match
- Acquires exclusive lock via LOCKREAD
- Must be followed by UPDATE_ACCOUNT_RECORD or transaction abort
- Used within TMF transactions for atomic updates

**Locking Behavior**:
- Exclusive lock prevents concurrent updates
- Lock held until WRITEUPDATE or transaction abort
- Deadlock prevention through consistent lock ordering

**Transaction Integration**:
- Must be called within active TMF transaction
- Lock automatically released on transaction abort
- Ensures ACID properties for account updates

### UPDATE_ACCOUNT_RECORD
**Purpose**: Writes updated account record in place
**Business Logic**:
- Updates previously locked account record
- Must follow READ_ACCOUNT_FOR_UPDATE in same transaction
- Releases record lock on completion
- Atomic update within TMF transaction boundary

**Data Integrity**:
- In-place update preserves key structure
- Maintains referential integrity
- Consistent with TMF transaction semantics

### WRITE_AUDIT_RECORD
**Purpose**: Appends audit record to AUDITLOG file
**Business Logic**:
- Appends new audit record with time-based key
- Written within TMF transaction for consistency
- Automatic rollback on transaction abort
- Sequential write maintains audit trail order

**Audit Trail Integrity**:
- Time-based keys ensure chronological order
- Atomic write with business transaction
- Immutable audit trail (append-only)

### BUILD_AUDIT_REC
**Purpose**: Constructs audit record from transaction data
**Business Logic**:
- Populates audit record structure from input parameters
- Generates julian timestamp for record key
- Captures terminal ID and node number for traceability
- Standardizes audit record format across all transactions

**Audit Data Elements**:
- Transaction type and amount
- Source and destination accounts
- Balance after transaction
- Transaction status and timestamp
- Terminal and node identification

**Traceability**:
- Links audit records to specific terminals
- Captures NonStop node for distributed processing
- Provides complete transaction audit trail

## Data Access Patterns

### Read Operations
- Shared access for balance inquiries
- No locking for read-only operations
- Consistent reads from Enscribe file system
- Error handling for missing records

### Update Operations
- Exclusive locking for data consistency
- TMF transaction integration
- Atomic read-modify-write cycles
- Automatic rollback on failures

### Audit Operations
- Append-only writes to audit log
- Time-based sequential keys
- Transaction-consistent audit trail
- Immutable audit record storage

## Error Handling

### File I/O Errors
- STATUS_ERR_FILE_IO for Enscribe errors
- STATUS_ERR_NOT_FOUND for missing keys
- Graceful degradation for non-critical errors
- Process termination for critical file failures

### Key Lookup Errors
- Distinguishes between "not found" and I/O errors
- Consistent error code mapping
- Appropriate error propagation to callers

### Transaction Integration
- Database errors trigger TMF transaction abort
- Consistent error handling across all operations
- Audit trail of failed operations

## Performance Considerations

### File Access Optimization
- Shared file access for concurrent processing
- Efficient key positioning for record access
- Minimal lock duration for update operations

### Audit Log Performance
- Sequential writes for optimal performance
- Time-based keys for efficient access patterns
- Minimal overhead for audit record generation

## Microservice Mapping
This module will become the **Account Service** responsible for:
- Account data management and persistence
- Account record CRUD operations
- Audit trail management
- Data consistency and integrity enforcement