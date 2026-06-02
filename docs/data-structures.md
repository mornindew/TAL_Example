# Data Structure Mappings

## Core Data Structures from ATMDEF.TAL

### account_rec
**Purpose**: Maps directly to Enscribe key-sequenced file record for account data
**Size**: 80 bytes total
**Key Field**: acct_id (bytes 0-7)

```tal
STRUCT account_rec;
BEGIN
  STRING   acct_id[0:7];        ! 8-byte ASCII account identifier (key)
  STRING   holder_name[0:29];   ! 30-byte cardholder name, space-padded
  STRING   acct_type[0:9];      ! 10-byte type: "CHECKING  ","SAVINGS   ","BUSINESS  "
  FIXED(2) balance;             ! Current ledger balance  (FIXED(2) = scaled INT(4))
  FIXED(2) available_bal;       ! Available balance after holds
  STRING   pin_block[0:7];      ! 8-byte ISO-0 PIN block (HSM-encrypted in production)
  INT      pin_attempts;        ! Failed PIN attempt counter (0-3)
  INT      acct_status;         ! 0=ACTIVE 1=FROZEN 2=LOCKED 3=CLOSED
  INT      acct_flags;          ! Bit field: b0=overdraft b1=wire b2=intl
  INT      filler;              ! Pad to even word boundary
END;
```

**Business Rules**:
- `acct_id`: Primary key, 8 bytes ASCII, right-padded with spaces
- `balance`/`available_bal`: FIXED(2) scaled by 100 (cents), e.g., $4820.00 = 482000
- `pin_block`: ISO-0 format, HSM-encrypted in production
- `pin_attempts`: 0-3, account locked at MAX_PIN_ATTEMPTS (3)
- `acct_status`: 0=ACTIVE, 1=FROZEN, 2=LOCKED, 3=CLOSED
- `acct_flags`: Bit field for account features

### audit_rec
**Purpose**: Transaction audit trail record written to AUDITLOG file
**Size**: 64 bytes total
**Key**: julian_timestamp(8 bytes) + sequence_num(4 bytes)

```tal
STRUCT audit_rec;
BEGIN
  INT(4)   julian_ts;           ! JULIANTIMESTAMP at transaction time
  INT      seq_num;             ! Per-second sequence number for uniqueness
  INT      txn_type;            ! TXN_* literal (see transaction types)
  STRING   src_acct_id[0:7];   ! Source account ID
  STRING   dst_acct_id[0:7];   ! Destination account ID (transfers only)
  FIXED(2) txn_amount;         ! Transaction amount
  FIXED(2) balance_after;      ! Account balance after transaction
  INT      txn_status;         ! STATUS_* result code
  INT      terminal_id;        ! Physical ATM terminal identifier
  INT      node_number;        ! NonStop node number (\NODE)
  INT      filler[0:1];        ! Pad to 64-byte boundary
END;
```

**Business Rules**:
- `julian_ts`: Microseconds since J2000 (NonStop JULIANTIMESTAMP)
- `seq_num`: Ensures unique keys for concurrent transactions
- `txn_type`: TXN_WITHDRAWAL, TXN_DEPOSIT, TXN_TRANSFER_DR/CR, etc.
- `dst_acct_id`: Only populated for transfer transactions
- Complete audit trail for compliance and fraud detection

### session_rec
**Purpose**: In-memory session state for active ATM sessions
**Size**: 48 bytes total
**Scope**: Process data segment, not persisted to disk

```tal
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
END;
```

**Business Rules**:
- `session_state`: STATE_IDLE, STATE_CARD_READ, STATE_PIN_ENTRY, STATE_AUTHED, etc.
- `tmf_tag`: Active TMF transaction identifier, 0 if no transaction open
- `pending_amount`: Staged transaction amount for confirmation phase
- Session lifecycle managed by SESSION.TAL module

## Message Structures

### atm_request_msg
**Purpose**: Fixed-format message from terminal controller to ATM server
**Transport**: PATHSEND (Guardian IPC)

```tal
STRUCT atm_request_msg;
BEGIN
  INT      msg_type;            ! MSG_* literal
  INT      terminal_id;        ! Physical ATM terminal number
  INT      msg_seq;            ! Sequence number for duplicate detection
  INT      filler;             ! Pad to word boundary
  STRING   acct_id[0:7];       ! Used by: CARD_INSERT, all transactions
  STRING   pin_block[0:7];     ! Used by: PIN_ENTRY
  STRING   dest_acct_id[0:7];  ! Used by: TRANSFER
  FIXED(2) amount;             ! Used by: WITHDRAW, DEPOSIT, TRANSFER
END;
```

**Message Types**:
- `MSG_CARD_INSERT = 1`: Card reader data
- `MSG_PIN_ENTRY = 2`: PIN pad input
- `MSG_WITHDRAW = 3`: Withdrawal request
- `MSG_DEPOSIT = 4`: Deposit request
- `MSG_TRANSFER = 5`: Transfer request
- `MSG_BALANCE_INQUIRY = 6`: Balance inquiry
- `MSG_SESSION_END = 7`: Session termination

### atm_reply_msg
**Purpose**: Reply message from ATM server to terminal controller

```tal
STRUCT atm_reply_msg;
BEGIN
  INT      status;             ! STATUS_* result code
  INT      msg_type;           ! Echoes request msg_type
  INT      msg_seq;            ! Echoes request msg_seq
  INT      filler;
  FIXED(2) balance;            ! Current balance (BALANCE_INQUIRY, post-txn)
  FIXED(2) available;          ! Available balance
  STRING   acct_holder[0:29];  ! Cardholder name (for receipt display)
  STRING   acct_type[0:9];     ! Account type string
  INT      pin_attempts_left;  ! Remaining PIN attempts after failure
  INT      reply_flags;        ! Bit field: b0=receipt_ready b1=card_eject
END;
```

### card_data_msg
**Purpose**: Card reader data from terminal controller

```tal
STRUCT card_data_msg;
BEGIN
  STRING   acct_id[0:7];        ! Primary account number (8 ASCII bytes)
  STRING   card_holder[0:29];   ! Cardholder name from track-1
  INT      card_type;           ! 0=magnetic  1=EMV chip  2=contactless
  INT      expiry_month;        ! Card expiry month (1-12)
  INT      expiry_year;         ! Card expiry year  (e.g. 2027)
  INT      service_code;        ! Track-2 service code
  INT      filler[0:2];         ! Pad to word boundary
END;
```

### pin_entry_msg
**Purpose**: PIN pad input from EPP (Encrypted PIN Pad)

```tal
STRUCT pin_entry_msg;
BEGIN
  STRING   pin_block[0:7];      ! 8-byte ISO-0 PIN block from EPP
  INT      pin_len;             ! Number of digits entered (always 4 for demo)
  INT      epp_status;          ! 0=OK  1=timeout  2=cancel  3=tamper
END;
```

## Business Rule Limits

### Transaction Limits (FIXED(2) scaled by 100 - cents)
```tal
LITERAL LIMIT_WITHDRAWAL_MAX = 100000;  ! $1,000.00  (100000 cents)
LITERAL LIMIT_DEPOSIT_MAX    = 5000000; ! $50,000.00
LITERAL LIMIT_TRANSFER_MAX   = 2500000; ! $25,000.00
LITERAL MAX_PIN_ATTEMPTS     = 3;
```

### File Specifications
```tal
LITERAL ACCT_FILE_KEYLEN  = 8;    ! Account ID key length in bytes
LITERAL ACCT_REC_LEN      = 80;   ! Account record length in bytes
LITERAL AUDIT_FILE_KEYLEN = 12;   ! Audit log key: julian_ts(8) + seq(4)
LITERAL AUDIT_REC_LEN     = 64;   ! Audit record length in bytes
LITERAL SESSION_REC_LEN   = 48;   ! Session record length in bytes
```

### File Names (Guardian fully-qualified)
```tal
LITERAL ACCT_FILE_NAME    = "$DATA1.ATMSYS.ACCOUNTS";
LITERAL AUDIT_FILE_NAME   = "$DATA1.ATMSYS.AUDITLOG";
LITERAL SESSION_FILE_NAME = "$DATA1.ATMSYS.SESSIONS";
```

## Status Codes

### Success and Error Codes
```tal
LITERAL STATUS_SUCCESS          = 0;   ! Operation completed successfully
LITERAL STATUS_ERR_INVALID_AMT  = 1;   ! Amount is zero, negative, or malformed
LITERAL STATUS_ERR_INSUFF_FUNDS = 2;   ! Available balance < requested amount
LITERAL STATUS_ERR_LIMIT_EXCEED = 3;   ! Amount exceeds per-transaction limit
LITERAL STATUS_ERR_NO_DEST      = 4;   ! Transfer destination not specified
LITERAL STATUS_ERR_NOT_FOUND    = 5;   ! Enscribe key lookup returned no record
LITERAL STATUS_ERR_TXN_ABORT    = 6;   ! TMF transaction was aborted
LITERAL STATUS_ERR_PIN_FAIL     = 7;   ! PIN verification failed
LITERAL STATUS_ERR_ACCT_LOCKED  = 8;   ! Account locked — max PIN attempts
LITERAL STATUS_ERR_FILE_IO      = 9;   ! Enscribe file I/O error
LITERAL STATUS_ERR_TMF          = 10;  ! TMF BEGINTRANSACTION / ENDTRANSACTION fault
```

### Transaction Types
```tal
LITERAL TXN_WITHDRAWAL    = 1;
LITERAL TXN_DEPOSIT       = 2;
LITERAL TXN_TRANSFER_DR   = 3;   ! Debit leg of a transfer
LITERAL TXN_TRANSFER_CR   = 4;   ! Credit leg of a transfer
LITERAL TXN_BALANCE_INQ   = 5;
LITERAL TXN_SESSION_START = 6;
LITERAL TXN_SESSION_END   = 7;
```

### Session States
```tal
LITERAL STATE_IDLE         = 0;
LITERAL STATE_CARD_READ    = 1;
LITERAL STATE_PIN_ENTRY    = 2;
LITERAL STATE_AUTHED       = 3;
LITERAL STATE_TXN_SELECT   = 4;
LITERAL STATE_TXN_AMOUNT   = 5;
LITERAL STATE_TXN_CONFIRM  = 6;
LITERAL STATE_RECEIPT      = 7;
LITERAL STATE_SESSION_END  = 8;
```

## EMS Event Numbers

### System Events
```tal
LITERAL EMS_ATM_INFO      = 1000;
LITERAL EMS_ATM_WARN      = 1001;
LITERAL EMS_ATM_ERROR     = 1002;
```

### Transaction Events
```tal
LITERAL EMS_TXN_COMMIT    = 1010;
LITERAL EMS_TXN_ABORT     = 1011;
```

### Security Events
```tal
LITERAL EMS_PIN_FAIL      = 1020;
LITERAL EMS_ACCT_LOCK     = 1021;
```

### Session Events
```tal
LITERAL EMS_SESSION_START = 1030;
LITERAL EMS_SESSION_END   = 1031;
```

## Data Mapping Considerations for Modernization

### Key Preservation Requirements
1. **Account ID Format**: 8-byte ASCII, space-padded format must be maintained
2. **Monetary Amounts**: FIXED(2) scaling (cents) must be preserved for precision
3. **Audit Trail**: Complete transaction history with microsecond timestamps
4. **Status Codes**: Comprehensive error handling codes for all failure modes
5. **Session State**: State machine transitions must be preserved

### Security Considerations
1. **PIN Block Format**: ISO-0 standard with HSM encryption
2. **Audit Integrity**: Tamper-evident audit records with timestamps
3. **Account Locking**: Automatic lockout after failed PIN attempts
4. **Transaction Limits**: Configurable business rule enforcement

### Performance Considerations
1. **Record Locking**: Concurrent access control for account updates
2. **TMF Integration**: ACID transaction boundaries for data consistency
3. **File Structures**: Optimized key-sequenced access patterns
4. **Message Formats**: Fixed-length structures for efficient IPC

This data structure mapping provides the foundation for preserving data integrity, business rules, and security controls during system modernization.