# Data Structures and Relationships

## Overview
This document maps the data structures from the TAL modules and their relationships, providing the foundation for microservices data design.

## Core Data Structures

### account_rec
**Source**: ATMDEF.TAL  
**Purpose**: Primary account record stored in Enscribe ACCOUNTS file  
**Key**: acct_id (8 bytes, ASCII)

```
STRUCT account_rec;
BEGIN
  STRING   acct_id[0:7];        ! 8-byte ASCII account identifier (PRIMARY KEY)
  STRING   holder_name[0:29];   ! 30-byte cardholder name, space-padded
  STRING   acct_type[0:9];      ! 10-byte type: "CHECKING  ","SAVINGS   ","BUSINESS  "
  FIXED(2) balance;             ! Current ledger balance (scaled by 100 = cents)
  FIXED(2) available_bal;       ! Available balance after holds
  STRING   pin_block[0:7];      ! 8-byte ISO-0 PIN block (HSM-encrypted)
  INT      pin_attempts;        ! Failed PIN attempt counter (0-3)
  INT      acct_status;         ! 0=ACTIVE 1=FROZEN 2=LOCKED 3=CLOSED
  INT      acct_flags;          ! Bit field: b0=overdraft b1=wire b2=intl
  INT      filler;              ! Pad to even word boundary
END;  ! 80 bytes total
```

**Business Rules**:
- acct_id must be unique across system
- balance and available_bal maintained in cents (FIXED(2) * 100)
- pin_block encrypted by HSM, never stored in plaintext
- acct_status controls transaction permissions

### audit_rec
**Source**: ATMDEF.TAL  
**Purpose**: Immutable audit trail record for all transactions  
**Key**: julian_ts (8 bytes) + seq_num (4 bytes)

```
STRUCT audit_rec;
BEGIN
  INT(4)   julian_ts;           ! JULIANTIMESTAMP at transaction time (KEY PART 1)
  INT      seq_num;             ! Per-second sequence number (KEY PART 2)
  INT      txn_type;            ! TXN_* literal (WITHDRAWAL, DEPOSIT, etc.)
  STRING   src_acct_id[0:7];   ! Source account ID
  STRING   dst_acct_id[0:7];   ! Destination account ID (transfers only)
  FIXED(2) txn_amount;         ! Transaction amount in cents
  FIXED(2) balance_after;      ! Account balance after transaction
  INT      txn_status;         ! STATUS_* result code
  INT      terminal_id;        ! Physical ATM terminal identifier
  INT      node_number;        ! NonStop node number (\NODE)
  INT      filler[0:1];        ! Pad to 64-byte boundary
END;  ! 64 bytes total
```

**Business Rules**:
- Append-only (immutable audit trail)
- Time-based key ensures chronological order
- Every transaction generates audit record
- Written within TMF transaction for consistency

### session_rec
**Source**: ATMDEF.TAL  
**Purpose**: In-memory session state (not persisted to disk)

```
STRUCT session_rec;
BEGIN
  STRING   acct_id[0:7];       ! Authenticated account ID
  INT      session_state;      ! STATE_* literal (current ATM state)
  INT      pin_attempts;       ! Failed PIN attempts this session
  INT      tmf_tag;            ! TMF transaction tag from BEGINTRANSACTION
  FIXED(2) pending_amount;     ! Amount staged for current transaction
  STRING   xfer_dest[0:7];     ! Transfer destination account ID
  INT(4)   session_start_ts;   ! JULIANTIMESTAMP of session open
  INT      terminal_id;        ! ATM terminal number
  INT      session_flags;      ! Bit field session attributes
END;  ! 48 bytes total
```

**Business Rules**:
- One session per terminal connection
- State machine controls transaction flow
- PIN attempts reset on successful auth or new session
- TMF tag tracks active transaction

### atm_request_msg
**Source**: ATMSVR.TAL  
**Purpose**: Fixed-format message from terminal controller

```
STRUCT atm_request_msg;
BEGIN
  INT      msg_type;            ! MSG_* literal (CARD_INSERT, PIN_ENTRY, etc.)
  INT      terminal_id;        ! Physical ATM terminal number
  INT      msg_seq;            ! Sequence number for duplicate detection
  INT      filler;             ! Pad to word boundary
  
  ! Variant fields (union-like structure)
  STRING   acct_id[0:7];       ! Used by: CARD_INSERT, all transactions
  STRING   pin_block[0:7];     ! Used by: PIN_ENTRY
  STRING   dest_acct_id[0:7];  ! Used by: TRANSFER
  FIXED(2) amount;             ! Used by: WITHDRAW, DEPOSIT, TRANSFER
END;
```

**Business Rules**:
- msg_type determines which variant fields are valid
- msg_seq enables duplicate detection
- terminal_id identifies source ATM

### atm_reply_msg
**Source**: ATMSVR.TAL  
**Purpose**: Fixed-format reply to terminal controller

```
STRUCT atm_reply_msg;
BEGIN
  INT      status;             ! STATUS_* result code
  INT      msg_type;           ! Echoes request msg_type
  INT      msg_seq;            ! Echoes request msg_seq
  INT      filler;

  FIXED(2) balance;            ! Current balance (post-transaction)
  FIXED(2) available;          ! Available balance
  STRING   acct_holder[0:29];  ! Cardholder name (for receipt display)
  STRING   acct_type[0:9];     ! Account type string
  INT      pin_attempts_left;  ! Remaining PIN attempts after failure
  INT      reply_flags;        ! Bit field: b0=receipt_ready b1=card_eject
END;
```

**Business Rules**:
- status indicates success/failure of operation
- balance fields updated after successful transactions
- reply_flags control terminal hardware actions

### card_data_msg
**Source**: CARDPIN.TAL  
**Purpose**: Card reader data from terminal controller

```
STRUCT card_data_msg;
BEGIN
  STRING   acct_id[0:7];        ! Primary account number (8 ASCII bytes)
  STRING   card_holder[0:29];   ! Cardholder name from track-1
  INT      card_type;           ! 0=magnetic 1=EMV chip 2=contactless
  INT      expiry_month;        ! Card expiry month (1-12)
  INT      expiry_year;         ! Card expiry year (e.g. 2027)
  INT      service_code;        ! Track-2 service code
  INT      filler[0:2];         ! Pad to word boundary
END;  ! 48 bytes
```

### pin_entry_msg
**Source**: CARDPIN.TAL  
**Purpose**: PIN entry result from EPP hardware

```
STRUCT pin_entry_msg;
BEGIN
  STRING   pin_block[0:7];      ! 8-byte ISO-0 PIN block from EPP
  INT      pin_len;             ! Number of digits entered (always 4)
  INT      epp_status;          ! 0=OK 1=timeout 2=cancel 3=tamper
END;  ! 12 bytes
```

### log_entry
**Source**: ATMDEF.TAL  
**Purpose**: EMS event logging structure

```
STRUCT log_entry;
BEGIN
  INT      event_num;          ! EMS event number (EMS_ATM_* literal)
  INT      severity;           ! 0=INFO 1=WARN 2=ERROR
  INT(4)   julian_ts;          ! Timestamp
  STRING   msg_text[0:79];     ! 80-character message text
END;
```

## Entity Relationships

### Account → Audit Trail
- **Relationship**: One-to-Many
- **Key**: account_rec.acct_id → audit_rec.src_acct_id
- **Business Rule**: Every account transaction generates audit record
- **Integrity**: Audit records written within same TMF transaction as account updates

### Session → Account
- **Relationship**: Many-to-One (per session)
- **Key**: session_rec.acct_id → account_rec.acct_id
- **Business Rule**: Session must authenticate against valid account
- **Lifecycle**: Session references account from card insert to session end

### Terminal → Session
- **Relationship**: One-to-One (active session)
- **Key**: session_rec.terminal_id
- **Business Rule**: One active session per terminal
- **Concurrency**: Multiple terminals can operate simultaneously

### Transaction → Audit
- **Relationship**: One-to-One (minimum)
- **Key**: TMF transaction tag → audit_rec entries
- **Business Rule**: Every transaction generates at least one audit record
- **Special Case**: Transfers generate two audit records (debit + credit)

### Request → Reply
- **Relationship**: One-to-One
- **Key**: msg_seq correlates request to reply
- **Business Rule**: Every request generates exactly one reply
- **Timeout**: Replies must be sent within timeout period

## Data Flow Mapping

### Card Insert Flow
1. **Input**: card_data_msg from terminal
2. **Lookup**: account_rec by acct_id
3. **Update**: session_rec with account context
4. **Output**: atm_reply_msg with account holder info

### PIN Entry Flow
1. **Input**: pin_entry_msg from EPP
2. **Verify**: PIN against account_rec.pin_block
3. **Update**: session_rec.pin_attempts on failure
4. **Update**: account_rec.acct_status on lockout
5. **Output**: atm_reply_msg with attempts remaining

### Transaction Flow
1. **Input**: atm_request_msg with amount
2. **Begin**: TMF transaction
3. **Lock**: account_rec for update
4. **Validate**: Business rules and balances
5. **Update**: account_rec balances
6. **Write**: audit_rec within transaction
7. **Commit**: TMF transaction
8. **Output**: atm_reply_msg with new balance

### Session End Flow
1. **Input**: session end request
2. **Abort**: Any pending TMF transaction
3. **Write**: session end audit_rec
4. **Clear**: session_rec state
5. **Output**: atm_reply_msg with card eject flag

## Microservice Data Boundaries

### ATM Gateway Service
**Primary Data**: 
- atm_request_msg / atm_reply_msg (message translation)
- Terminal routing and connection state

**External Dependencies**:
- Session Service (session state)
- Transaction Service (business operations)
- Card-PIN Service (authentication)

### Transaction Service
**Primary Data**:
- Transaction processing logic
- Business rule validation
- TMF transaction management

**External Dependencies**:
- Account Service (account data)
- Audit Service (transaction logging)

### Account Service
**Primary Data**:
- account_rec (master account data)
- audit_rec (audit trail)
- Database file management

**External Dependencies**:
- None (foundational data service)

### Session Service
**Primary Data**:
- session_rec (session state)
- Session state machine
- TMF transaction lifecycle

**External Dependencies**:
- Account Service (account validation)
- Audit Service (session logging)

### Card-PIN Service
**Primary Data**:
- card_data_msg / pin_entry_msg
- PIN verification logic
- Account lockout management

**External Dependencies**:
- Account Service (account lookup/update)
- Session Service (session state)
- Audit Service (security events)

### Audit Service
**Primary Data**:
- log_entry (EMS events)
- Audit trail management
- Security event tracking

**External Dependencies**:
- None (receives data from all services)

## Data Consistency Patterns

### ACID Transactions
- **Scope**: Account updates + audit records
- **Mechanism**: NonStop TMF
- **Rollback**: Automatic on any failure
- **Isolation**: Record-level locking

### Session Consistency
- **Scope**: Session state + account state
- **Mechanism**: State machine validation
- **Recovery**: Session reset on errors
- **Timeout**: Automatic session cleanup

### Audit Consistency
- **Scope**: Business data + audit trail
- **Mechanism**: Same TMF transaction
- **Guarantee**: Audit matches business state
- **Immutability**: Append-only audit log

### Message Consistency
- **Scope**: Request/reply correlation
- **Mechanism**: Message sequence numbers
- **Duplicate Detection**: msg_seq tracking
- **Timeout**: Reply within SLA window

## Migration Considerations

### Data Partitioning
- Account data by account ID ranges
- Audit data by time ranges
- Session data by terminal ID

### Data Synchronization
- Real-time replication for account data
- Batch replication for audit data
- In-memory session data (no replication needed)

### Data Format Evolution
- Maintain backward compatibility for messages
- Version API contracts for gradual migration
- Preserve audit trail format for compliance

### Performance Optimization
- Cache frequently accessed account data
- Partition audit data by time for performance
- Optimize session data for low latency access