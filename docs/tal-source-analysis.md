# TAL Source Code Analysis

This document analyzes the TAL (Transaction Application Language) source code for the NonStop ATM Transaction Processing System to identify key implementation patterns, data structures, and business logic that must be preserved during modernization.

## Implementation Patterns

### TMF Transaction Pattern

The core transaction processing follows the NonStop TMF (Transaction Monitoring Facility) ACID pattern consistently across all mutating operations:

```tal
CALL BEGIN_TMF_TRANSACTION(error_code);
IF error_code <> 0 THEN ... RETURN; END;

CALL READ_ACCOUNT_FOR_UPDATE(acct_id, acct_rec, db_status);
IF db_status <> STATUS_SUCCESS THEN
  CALL ABORT_TMF_TRANSACTION;
  .status := db_status;
  RETURN;
END;

! ... mutate acct_rec fields ...

CALL UPDATE_ACCOUNT_RECORD(acct_rec, db_status);
IF db_status <> STATUS_SUCCESS THEN
  CALL ABORT_TMF_TRANSACTION;
  .status := db_status;
  RETURN;
END;

CALL COMMIT_TMF_TRANSACTION(error_code);
.status := error_code;
```

**Key Characteristics:**
- Every database modification is wrapped in a TMF transaction
- Read-for-update operations acquire record locks
- Any failure triggers automatic rollback via ABORT_TMF_TRANSACTION
- Audit records are written within the same transaction for consistency

### Enscribe Database Access

The system uses NonStop Enscribe key-sequenced files with specific access patterns:

**Read Operations:**
- `KEYPOSITION` to locate records by primary key
- `READ` for non-locking reads (balance inquiries)
- `LOCKREAD` for update operations (acquires record lock)

**Write Operations:**
- `WRITEUPDATE` for in-place record updates (after LOCKREAD)
- `WRITE` for new audit records (append-only)

**File Management:**
- Process-global file numbers (`acct_file_num`, `audit_file_num`)
- Shared access mode for concurrent ATM processes
- Synchronous I/O for transaction consistency

### Session State Management

Session state is managed through a process-global `session_rec` structure with a finite state machine:

**States:**
- `STATE_IDLE` → `STATE_CARD_READ` → `STATE_PIN_ENTRY` → `STATE_AUTHED` → `STATE_TXN_*`

**State Transitions:**
- Card insertion advances to PIN entry
- Successful PIN Verification enables transactions
- Session termination resets to idle state

### PIN Verification

The PIN Verification process follows strict security protocols:

```tal
PROC VERIFY_PIN(acct_id, entered_pin, .status) PUBLIC;
  ! Read account record (no lock needed — read-only operation)
  CALL READ_ACCOUNT_RECORD(acct_id, acct_buf, db_status);
  
  ! Check for already-locked account
  IF acct_buf.acct_status = 2 THEN
  BEGIN
    .status := STATUS_ERR_ACCT_LOCKED;
    RETURN;
  END;
  
  ! Compare entered PIN against stored PIN block
  ! Production: replace with HSM call
  match := TRUE;
  FOR i := 0 TO 3 DO
  BEGIN
    IF entered_pin[i] <> acct_buf.pin_block[i] THEN
      match := FALSE;
  END;
  
  .status := IF match THEN STATUS_SUCCESS ELSE STATUS_ERR_PIN_FAIL;
END;
```

### Error Handling Pattern

Consistent error handling with status codes and logging:

```tal
IF error_condition THEN
BEGIN
  CALL LOG_ERROR("descriptive message", length);
  .status := STATUS_ERR_*;
  RETURN;
END;
```

## Data Structures

### account_rec (80 bytes)
Primary account record stored in Enscribe ACCOUNTS file:

```tal
STRUCT account_rec;
BEGIN
  STRING   acct_id[0:7];        ! 8-byte account key
  STRING   holder_name[0:29];   ! 30-byte cardholder name
  STRING   acct_type[0:9];      ! Account type (CHECKING/SAVINGS/BUSINESS)
  FIXED(2) balance;             ! Current ledger balance (scaled by 100)
  FIXED(2) available_bal;       ! Available balance after holds
  STRING   pin_block[0:7];      ! 8-byte encrypted PIN block
  INT      pin_attempts;        ! Failed PIN counter (0-3)
  INT      acct_status;         ! 0=ACTIVE 1=FROZEN 2=LOCKED 3=CLOSED
  INT      acct_flags;          ! Bit field for account features
  INT      filler;              ! Word boundary padding
END;
```

### audit_rec (64 bytes)
Audit trail record for all transactions:

```tal
STRUCT audit_rec;
BEGIN
  INT(4)   julian_ts;           ! Transaction timestamp
  INT      seq_num;             ! Sequence number for uniqueness
  INT      txn_type;            ! Transaction type (TXN_*)
  STRING   src_acct_id[0:7];   ! Source account
  STRING   dst_acct_id[0:7];   ! Destination account (transfers)
  FIXED(2) txn_amount;         ! Transaction amount
  FIXED(2) balance_after;      ! Account balance after transaction
  INT      txn_status;         ! Result status code
  INT      terminal_id;        ! ATM terminal identifier
  INT      node_number;        ! NonStop node number
  INT      filler[0:1];        ! Padding
END;
```

### session_rec (48 bytes)
In-memory session state (not persisted):

```tal
STRUCT session_rec;
BEGIN
  STRING   acct_id[0:7];       ! Authenticated account
  INT      session_state;      ! Current state machine position
  INT      pin_attempts;       ! Failed PIN attempts this session
  INT      tmf_tag;            ! Active TMF transaction tag
  FIXED(2) pending_amount;     ! Staged transaction amount
  STRING   xfer_dest[0:7];     ! Transfer destination account
  INT(4)   session_start_ts;   ! Session start timestamp
  INT      terminal_id;        ! ATM terminal number
  INT      session_flags;      ! Session attributes
END;
```

### Message Structures

**atm_request_msg / atm_reply_msg:** PATHWAY IPC message formats
**card_data_msg:** Card reader interface structure  
**pin_entry_msg:** Encrypted PIN pad interface structure

## Business Rules

### Transaction Limits
Enforced before TMF transaction begins:

```tal
LITERAL LIMIT_WITHDRAWAL_MAX = 100000;  ! $1,000.00
LITERAL LIMIT_DEPOSIT_MAX    = 5000000; ! $50,000.00  
LITERAL LIMIT_TRANSFER_MAX   = 2500000; ! $25,000.00
```

### PIN Security
- Maximum 3 PIN attempts (`MAX_PIN_ATTEMPTS = 3`)
- Account locking after repeated PIN failures
- PIN verification via HSM in production (simulated in demo)
- PIN block stored as 8-byte encrypted value

### Account Status Controls
- Status 0 = ACTIVE (normal operations)
- Status 1 = FROZEN (no transactions)
- Status 2 = LOCKED (PIN failures)
- Status 3 = CLOSED (account terminated)

### Balance Validation
- Withdrawal amount must not exceed `available_bal`
- Available balance may be less than ledger balance due to holds
- All amounts stored as `FIXED(2)` scaled by 100 (cents)

### Transaction limits
All transaction types enforce specific monetary limits:
- Insufficient funds checking for withdrawals and transfers
- Maximum transaction amount validation
- Business rule enforcement before TMF transaction begins

## Critical Business Logic

### Atomic transfers
The `TRANSFER_FUNDS` procedure demonstrates critical atomicity requirements:

1. **Single TMF Transaction:** Both debit and credit operations occur within one transaction
2. **Dual Record locking:** Both source and destination accounts are locked
3. **Rollback on Any Failure:** If either update fails, both are rolled back
4. **Dual Audit Records:** Separate audit entries for debit and credit legs

### Record locking Strategy
- `READ_ACCOUNT_FOR_UPDATE` acquires exclusive record lock
- Lock held until `COMMIT_TMF_TRANSACTION` or `ABORT_TMF_TRANSACTION`
- Prevents concurrent modifications to same account
- Deadlock prevention through consistent lock ordering

### Audit trail Integrity
- Every transaction writes audit record within same TMF transaction
- Audit records include before/after balances
- Timestamp and sequence number ensure uniqueness
- Failed transactions also logged with error status

### Security controls
- PIN verification before any financial transaction
- Account locking after repeated PIN failures
- Session state validation for each operation
- Terminal and node identification in audit trail

### Error handling and Recovery
- Comprehensive status code system (`STATUS_*` literals)
- Automatic Transaction rollback on any failure
- EMS (Event Management System) logging for monitoring
- Process restart capability via PATHWAY framework

### State machine Integrity
Session state transitions are strictly controlled:
- Card insertion → PIN entry → Authentication → Transaction selection
- Invalid state transitions rejected
- Session cleanup on abnormal termination
- TMF transaction abort on session end

## Modernization Considerations

### Must Preserve
1. **ACID Transaction Semantics:** All database operations must maintain atomicity, consistency, isolation, and durability
2. **Record Locking Behavior:** Concurrent access control must prevent race conditions
3. **Business Rule Enforcement:** Transaction limits, PIN security, and account status controls
4. **Audit Trail Completeness:** Every transaction must be logged with full context
5. **State Machine Logic:** Session flow control and validation rules
6. **Error Handling Patterns:** Comprehensive error detection and recovery

### Architecture Dependencies
1. **TMF Transaction Coordination:** Modern equivalent needed for distributed transactions
2. **Enscribe File Semantics:** Key-sequenced file behavior and locking
3. **PATHWAY IPC:** Message-based communication between terminal and server
4. **EMS Logging:** System-wide event management and monitoring
5. **Process Fault Tolerance:** Automatic restart and recovery capabilities

### Data Migration Requirements
1. **Account Records:** 80-byte fixed-format records with specific field layouts
2. **Audit History:** Preserve existing audit trail with timestamp ordering
3. **PIN Block Format:** Maintain compatibility with existing encrypted PIN data
4. **Balance Precision:** FIXED(2) decimal scaling (cents) must be preserved

### Security Considerations
1. **PIN Block Encryption:** HSM integration for PIN verification
2. **Audit Immutability:** Audit records must not be modifiable after creation
3. **Session Security:** Prevent session hijacking and replay attacks
4. **Access Controls:** Terminal authentication and authorization

This analysis provides the foundation for preserving critical business logic and data integrity during modernization while identifying areas where modern architectural patterns can be applied.