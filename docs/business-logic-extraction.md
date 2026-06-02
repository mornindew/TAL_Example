# Business Logic Extraction

This document extracts business logic from the TAL procedure mappings in the ATM Transaction Processing System to define functional requirements and business rules for microservices design.

## Procedure-to-Function Mappings

### Core Transaction Procedures

| TAL Procedure | Business Function | Module | Microservice Mapping |
|---|---|---|---|
| `DEBIT_ACCOUNT` | Account withdrawal with validation | `TRANSACT.TAL` | Transaction Service |
| `CREDIT_ACCOUNT` | Account deposit with validation | `TRANSACT.TAL` | Transaction Service |
| `TRANSFER_FUNDS` | Inter-account atomic transfer | `TRANSACT.TAL` | Transaction Service |
| `GET_ACCOUNT_BALANCE` | Balance inquiry (read-only) | `TRANSACT.TAL` | Account Service |
| `VERIFY_PIN` | PIN validation against stored hash | `TRANSACT.TAL` | Authentication Service |

### Authentication & Session Procedures

| TAL Procedure | Business Function | Module | Microservice Mapping |
|---|---|---|---|
| `PROCESS_CARD_INSERT` | Card validation and account lookup | `CARDPIN.TAL` | Authentication Service |
| `PROCESS_PIN_ENTRY` | PIN entry processing with lockout | `CARDPIN.TAL` | Authentication Service |
| `LOCK_ACCOUNT` | Account lockout after failed attempts | `CARDPIN.TAL` | Account Service |
| `EJECT_CARD` | Card ejection command | `CARDPIN.TAL` | Session Service |

### Session Management Procedures

| TAL Procedure | Business Function | Module | Microservice Mapping |
|---|---|---|---|
| `INIT_SESSION` | Session initialization | `SESSION.TAL` | Session Service |
| `BEGIN_TMF_TRANSACTION` | Transaction boundary start | `SESSION.TAL` | Transaction Service |
| `COMMIT_TMF_TRANSACTION` | Transaction commit | `SESSION.TAL` | Transaction Service |
| `ABORT_TMF_TRANSACTION` | Transaction rollback | `SESSION.TAL` | Transaction Service |
| `END_SESSION` | Session cleanup | `SESSION.TAL` | Session Service |

### Data Access Procedures

| TAL Procedure | Business Function | Module | Microservice Mapping |
|---|---|---|---|
| `READ_ACCOUNT_RECORD` | Account data retrieval | `DBACCESS.TAL` | Account Service |
| `READ_ACCOUNT_FOR_UPDATE` | Account data with pessimistic lock | `DBACCESS.TAL` | Account Service |
| `UPDATE_ACCOUNT_RECORD` | Account data persistence | `DBACCESS.TAL` | Account Service |
| `WRITE_AUDIT_RECORD` | Transaction audit logging | `DBACCESS.TAL` | Audit Service |

### Message Handling Procedures

| TAL Procedure | Business Function | Module | Microservice Mapping |
|---|---|---|---|
| `HANDLE_WITHDRAW` | Withdrawal request processing | `ATMSVR.TAL` | API Gateway |
| `HANDLE_DEPOSIT` | Deposit request processing | `ATMSVR.TAL` | API Gateway |
| `HANDLE_TRANSFER` | Transfer request processing | `ATMSVR.TAL` | API Gateway |
| `HANDLE_BALANCE_INQ` | Balance inquiry processing | `ATMSVR.TAL` | API Gateway |
| `HANDLE_SESSION_END` | Session termination | `ATMSVR.TAL` | API Gateway |

## Core Transaction Flows

### Debit Transaction Flow

```
1. Input Validation
   - Amount > 0
   - Amount <= LIMIT_WITHDRAWAL_MAX
   
2. Transaction Boundary
   - BEGIN_TMF_TRANSACTION
   
3. Account Locking
   - READ_ACCOUNT_FOR_UPDATE (pessimistic lock)
   
4. Business Rule Validation
   - amount <= account.available_bal
   
5. Account Mutation
   - account.balance -= amount
   - account.available_bal -= amount
   
6. Persistence
   - UPDATE_ACCOUNT_RECORD
   - WRITE_AUDIT_RECORD (TXN_WITHDRAWAL)
   
7. Transaction Commit
   - COMMIT_TMF_TRANSACTION
   
8. Error Handling
   - Any failure → ABORT_TMF_TRANSACTION
   - Return appropriate STATUS_ERR_* code
```

### Credit Transaction Flow

```
1. Input Validation
   - Amount > 0
   - Amount <= LIMIT_DEPOSIT_MAX
   
2. Transaction Boundary
   - BEGIN_TMF_TRANSACTION
   
3. Account Locking
   - READ_ACCOUNT_FOR_UPDATE
   
4. Account Mutation
   - account.balance += amount
   - account.available_bal += amount
   
5. Persistence
   - UPDATE_ACCOUNT_RECORD
   - WRITE_AUDIT_RECORD (TXN_DEPOSIT)
   
6. Transaction Commit
   - COMMIT_TMF_TRANSACTION
```

### Transfer Transaction Flow

```
1. Input Validation
   - Amount > 0
   - Amount <= LIMIT_TRANSFER_MAX
   - Source ≠ Destination account
   
2. Single Transaction Boundary
   - BEGIN_TMF_TRANSACTION (covers both accounts)
   
3. Dual Account Locking
   - READ_ACCOUNT_FOR_UPDATE (source account)
   - Validate source.available_bal >= amount
   - READ_ACCOUNT_FOR_UPDATE (destination account)
   
4. Atomic Account Mutations
   - source.balance -= amount
   - source.available_bal -= amount
   - destination.balance += amount
   - destination.available_bal += amount
   
5. Dual Persistence
   - UPDATE_ACCOUNT_RECORD (source)
   - UPDATE_ACCOUNT_RECORD (destination)
   - WRITE_AUDIT_RECORD (TXN_TRANSFER_DR)
   - WRITE_AUDIT_RECORD (TXN_TRANSFER_CR)
   
6. Atomic Commit
   - COMMIT_TMF_TRANSACTION (both updates durable)
```

### Balance Inquiry Flow

```
1. Session Validation
   - session_state = STATE_AUTHED
   
2. Read-Only Access
   - READ_ACCOUNT_RECORD (no lock required)
   
3. Response
   - Return balance and available_bal
   - No TMF transaction needed (consistent read)
```

## Data Entities and Relationships

### Core Data Entities

#### `account_rec` (80 bytes)
```
- acct_id[8]: Primary key, account identifier
- holder_name[30]: Cardholder name
- acct_type[10]: CHECKING/SAVINGS/BUSINESS
- balance: FIXED(2) ledger balance (cents)
- available_bal: FIXED(2) available balance
- pin_block[8]: ISO-0 encrypted PIN block
- pin_attempts: Failed PIN counter (0-3)
- acct_status: 0=ACTIVE, 1=FROZEN, 2=LOCKED, 3=CLOSED
- acct_flags: Bit field for features
```

#### `audit_rec` (64 bytes)
```
- julian_ts: Transaction timestamp
- seq_num: Sequence number for uniqueness
- txn_type: TXN_WITHDRAWAL/DEPOSIT/TRANSFER_DR/TRANSFER_CR
- src_acct_id[8]: Source account
- dst_acct_id[8]: Destination account (transfers)
- txn_amount: FIXED(2) transaction amount
- balance_after: FIXED(2) resulting balance
- txn_status: STATUS_SUCCESS or error code
- terminal_id: ATM terminal identifier
- node_number: NonStop node number
```

#### `session_rec` (48 bytes)
```
- acct_id[8]: Authenticated account
- session_state: STATE_IDLE/CARD_READ/PIN_ENTRY/AUTHED
- pin_attempts: Failed attempts this session
- tmf_tag: Active transaction identifier
- pending_amount: FIXED(2) staged transaction amount
- xfer_dest[8]: Transfer destination account
- session_start_ts: Session start timestamp
- terminal_id: ATM terminal number
```

#### `card_data_msg` (48 bytes)
```
- acct_id[8]: Account from magnetic stripe
- card_holder[30]: Name from track-1
- card_type: 0=magnetic, 1=EMV, 2=contactless
- expiry_month: Card expiration month
- expiry_year: Card expiration year
- service_code: Track-2 service code
```

#### `pin_entry_msg` (12 bytes)
```
- pin_block[8]: ISO-0 encrypted PIN block from EPP
- pin_len: Number of digits entered
- epp_status: 0=OK, 1=timeout, 2=cancel, 3=tamper
```

### Entity Relationships

```
account_rec (1) ←→ (N) audit_rec
  └─ One account has many audit records

session_rec (1) ←→ (1) account_rec  
  └─ One session references one account

card_data_msg (1) ←→ (1) account_rec
  └─ Card data maps to account record

audit_rec (N) ←→ (1) session_rec
  └─ Multiple audit records per session
```

## Service Boundaries

### Account Service
**Responsibilities:**
- Account data management (CRUD operations)
- Account status management (ACTIVE/FROZEN/LOCKED/CLOSED)
- Account lockout logic
- Balance inquiries

**Key Procedures:**
- `READ_ACCOUNT_RECORD`
- `READ_ACCOUNT_FOR_UPDATE` 
- `UPDATE_ACCOUNT_RECORD`
- `LOCK_ACCOUNT`
- `GET_ACCOUNT_BALANCE`

**Data Ownership:**
- `account_rec` entity
- Account business rules and validation

### Transaction Service
**Responsibilities:**
- Transaction processing (debit/credit/transfer)
- Transaction boundary management (ACID)
- Business rule enforcement (limits, validation)
- Transaction orchestration

**Key Procedures:**
- `DEBIT_ACCOUNT`
- `CREDIT_ACCOUNT`
- `TRANSFER_FUNDS`
- `BEGIN_TMF_TRANSACTION`
- `COMMIT_TMF_TRANSACTION`
- `ABORT_TMF_TRANSACTION`

**Business Rules:**
- `LIMIT_WITHDRAWAL_MAX` = $1,000.00
- `LIMIT_DEPOSIT_MAX` = $50,000.00
- `LIMIT_TRANSFER_MAX` = $25,000.00
- Insufficient funds validation
- Amount validation (> 0)

### Authentication Service
**Responsibilities:**
- PIN verification and validation
- Card data processing
- PIN attempt tracking and lockout
- Security event logging

**Key Procedures:**
- `VERIFY_PIN`
- `PROCESS_CARD_INSERT`
- `PROCESS_PIN_ENTRY`

**Security Rules:**
- `MAX_PIN_ATTEMPTS` = 3
- Account lockout after max attempts
- PIN block encryption (ISO-0 format)
- HSM integration for production

### Session Service
**Responsibilities:**
- Session lifecycle management
- Session state machine
- Session data persistence
- Card ejection control

**Key Procedures:**
- `INIT_SESSION`
- `END_SESSION`
- `EJECT_CARD`

**Session States:**
- `STATE_IDLE` = 0
- `STATE_CARD_READ` = 1
- `STATE_PIN_ENTRY` = 2
- `STATE_AUTHED` = 3
- `STATE_TXN_SELECT` = 4
- `STATE_TXN_AMOUNT` = 5
- `STATE_TXN_CONFIRM` = 6
- `STATE_RECEIPT` = 7
- `STATE_SESSION_END` = 8

### Audit Service
**Responsibilities:**
- Transaction audit logging
- Compliance record keeping
- Audit trail integrity
- Regulatory reporting

**Key Procedures:**
- `WRITE_AUDIT_RECORD`
- `BUILD_AUDIT_REC`

**Audit Events:**
- `TXN_WITHDRAWAL` = 1
- `TXN_DEPOSIT` = 2
- `TXN_TRANSFER_DR` = 3
- `TXN_TRANSFER_CR` = 4
- `TXN_BALANCE_INQ` = 5
- `TXN_SESSION_START` = 6
- `TXN_SESSION_END` = 7

## Business Rules and Constraints

### Transaction Limits
- **Withdrawal Limit**: `LIMIT_WITHDRAWAL_MAX` = 100000 cents ($1,000.00)
- **Deposit Limit**: `LIMIT_DEPOSIT_MAX` = 5000000 cents ($50,000.00)
- **Transfer Limit**: `LIMIT_TRANSFER_MAX` = 2500000 cents ($25,000.00)

### Security Rules
- **PIN Attempts**: `MAX_PIN_ATTEMPTS` = 3 before account lockout
- **PIN Format**: 4-digit numeric, stored as ISO-0 PIN block
- **Account Lockout**: Automatic after max PIN failures
- **Session Timeout**: Implicit in session state management

### Data Integrity Rules
- **ACID Transactions**: All mutations within TMF transaction boundaries
- **Pessimistic Locking**: `READ_ACCOUNT_FOR_UPDATE` for consistency
- **Audit Trail**: Every transaction logged to `audit_rec`
- **Balance Consistency**: `available_bal` ≤ `balance` always

### TMF Transaction ACID Pattern

Every mutating procedure in the TAL system follows the NonStop ACID pattern to ensure data consistency and transaction integrity:

```tal
CALL BEGIN_TMF_TRANSACTION(tmf_status);
IF tmf_status <> STATUS_SUCCESS THEN
BEGIN
  .status := STATUS_ERR_TMF;
  RETURN;
END;

CALL READ_ACCOUNT_FOR_UPDATE(acct_id, acct_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;
  .status := db_status;
  RETURN;
END;

! ... mutate acct_buf fields ...

CALL UPDATE_ACCOUNT_RECORD(acct_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;
  .status := db_status;
  RETURN;
END;

CALL COMMIT_TMF_TRANSACTION(tmf_status);
.status := tmf_status;
```

This ACID pattern ensures:
- **Atomicity**: All operations within a transaction succeed or fail together
- **Consistency**: Database constraints are maintained
- **Isolation**: Concurrent transactions don't interfere with each other
- **Durability**: Committed changes survive system failures

### Error Handling Patterns

#### Status Codes
- `STATUS_SUCCESS` = 0: Operation completed successfully
- `STATUS_ERR_INVALID_AMT` = 1: Amount validation failure
- `STATUS_ERR_INSUFF_FUNDS` = 2: Insufficient available balance
- `STATUS_ERR_LIMIT_EXCEED` = 3: Transaction limit exceeded
- `STATUS_ERR_NOT_FOUND` = 5: Account not found
- `STATUS_ERR_PIN_FAIL` = 7: PIN verification failed
- `STATUS_ERR_ACCT_LOCKED` = 8: Account locked due to PIN failures
- `STATUS_ERR_TMF` = 10: Transaction management failure

## Microservices Architecture Recommendations

### Service Communication Patterns
1. **Synchronous**: Account lookups, balance inquiries
2. **Asynchronous**: Audit logging, notifications
3. **Saga Pattern**: Multi-step transactions (transfers)
4. **Event Sourcing**: Audit trail and transaction history

### Data Consistency Strategies
1. **Strong Consistency**: Account balances (ACID transactions)
2. **Eventual Consistency**: Audit logs, reporting data
3. **Compensating Actions**: Failed transfer rollback
4. **Distributed Locking**: Cross-service account operations

### Technology Mapping
- **Transaction Service**: Requires ACID database (PostgreSQL, Oracle)
- **Account Service**: High-availability data store with locking
- **Authentication Service**: HSM integration, secure key management
- **Session Service**: In-memory cache with persistence (Redis)
- **Audit Service**: Append-only log store (Kafka, EventStore)