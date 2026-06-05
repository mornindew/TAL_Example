# ATM System Microservice Boundary Analysis

## Executive Summary

This document presents the microservice decomposition analysis of the existing TAL-based ATM system. The analysis identifies five distinct microservices based on domain boundaries, data ownership, and functional cohesion patterns found in the TAL modules.

## Service Boundary Map

### 1. Account Management Service
**Source Module:** `DBACCESS.TAL`  
**Domain:** Account Data Management  
**Primary Responsibilities:**
- Account data persistence and retrieval
- Account record CRUD operations  
- Account balance management
- Account status and locking mechanisms

**Data Ownership:**
- `ACCOUNTS` Enscribe file
- Account record structure (`account_rec`)
- Account status and metadata

**Key APIs:**
- `GET_ACCOUNT_BALANCE(account_id) -> (balance, available, status)`
- `READ_ACCOUNT(account_id) -> account_record`
- `UPDATE_ACCOUNT(account_record) -> status`
- `LOCK_ACCOUNT(account_id) -> status`

### 2. Transaction Processing Service
**Source Module:** `TRANSACT.TAL`  
**Domain:** Financial Transaction Processing  
**Primary Responsibilities:**
- Financial transaction processing (debit, credit, transfer)
- Business rule validation and enforcement
- ACID transaction coordination
- Balance calculations and updates
- Inter-account transfer orchestration

**Data Ownership:**
- Transaction business logic
- Transaction validation rules
- Transfer coordination state

**Key APIs:**
- `PROCESS_WITHDRAWAL(account_id, amount) -> (new_balance, status)`
- `PROCESS_DEPOSIT(account_id, amount) -> (new_balance, status)`
- `PROCESS_TRANSFER(src_account, dst_account, amount) -> (new_balance, status)`
- `VERIFY_PIN(account_id, pin) -> status`

### 3. Session Management Service
**Source Module:** `SESSION.TAL`  
**Domain:** Session and State Management  
**Primary Responsibilities:**
- ATM session state management
- Transaction lifecycle coordination
- PIN attempt tracking and security
- TMF transaction boundary management

**Data Ownership:**
- Session state (`session_rec`)
- Session security context
- Transaction coordination state

**Key APIs:**
- `CREATE_SESSION(terminal_id) -> session_id`
- `UPDATE_SESSION_STATE(session_id, new_state) -> status`
- `BEGIN_TRANSACTION(session_id) -> transaction_id`
- `COMMIT_TRANSACTION(session_id) -> status`
- `ABORT_TRANSACTION(session_id) -> status`

### 4. Audit and Logging Service
**Source Module:** `LOGGER.TAL`  
**Domain:** Audit Trail and Compliance  
**Primary Responsibilities:**
- Transaction audit logging
- Security event monitoring
- Compliance reporting
- EMS (Event Management System) integration

**Data Ownership:**
- `AUDITLOG` Enscribe file
- Audit record structure (`audit_rec`)
- EMS event formatting

**Key APIs:**
- `LOG_TRANSACTION(audit_record) -> status`
- `LOG_SECURITY_EVENT(event_type, details) -> status`
- `QUERY_AUDIT_TRAIL(criteria) -> audit_records`

### 5. Hardware Interface Service
**Source Module:** `CARDPIN.TAL`  
**Domain:** Hardware Device Integration  
**Primary Responsibilities:**
- Card reader interface management
- PIN pad integration and security
- Hardware Security Module (HSM) communication
- Physical device control and monitoring

**Data Ownership:**
- Hardware device state
- Card data processing
- PIN block encryption/decryption

**Key APIs:**
- `PROCESS_CARD_INSERT(card_data) -> status`
- `PROCESS_PIN_ENTRY(pin_data) -> status`
- `EJECT_CARD() -> status`
- `GET_DEVICE_STATUS() -> device_status`

## API Contracts for Inter-Service Communication

### Synchronous APIs

#### Account Management Service
```
GET_ACCOUNT_BALANCE:
  Input: account_id (STRING[8])
  Output: balance (FIXED[2]), available_balance (FIXED[2]), status (INT)
  Errors: NOT_FOUND, FILE_IO
  
READ_ACCOUNT_FOR_UPDATE:
  Input: account_id (STRING[8])
  Output: account_record (STRUCT), lock_token (STRING), status (INT)
  Errors: NOT_FOUND, FILE_IO, LOCK_TIMEOUT
  
UPDATE_ACCOUNT:
  Input: account_record (STRUCT), lock_token (STRING)
  Output: status (INT)
  Errors: LOCK_INVALID, FILE_IO, CONCURRENT_UPDATE
```

#### Transaction Processing Service
```
PROCESS_WITHDRAWAL:
  Input: account_id (STRING[8]), amount (FIXED[2])
  Output: new_balance (FIXED[2]), transaction_id (STRING), status (INT)
  Errors: INVALID_AMOUNT, INSUFFICIENT_FUNDS, LIMIT_EXCEEDED
  
PROCESS_DEPOSIT:
  Input: account_id (STRING[8]), amount (FIXED[2])
  Output: new_balance (FIXED[2]), transaction_id (STRING), status (INT)
  Errors: INVALID_AMOUNT, LIMIT_EXCEEDED
  
PROCESS_TRANSFER:
  Input: src_account (STRING[8]), dst_account (STRING[8]), amount (FIXED[2])
  Output: src_balance (FIXED[2]), transaction_id (STRING), status (INT)
  Errors: INVALID_AMOUNT, INSUFFICIENT_FUNDS, DESTINATION_NOT_FOUND
```

#### Session Management Service
```
CREATE_SESSION:
  Input: terminal_id (INT), account_id (STRING[8])
  Output: session_id (STRING[16]), status (INT)
  Errors: TERMINAL_BUSY, ACCOUNT_LOCKED
  
BEGIN_TRANSACTION:
  Input: session_id (STRING[16])
  Output: transaction_id (STRING[16]), status (INT)
  Errors: SESSION_INVALID, TMF_ERROR
  
COMMIT_TRANSACTION:
  Input: session_id (STRING[16]), transaction_id (STRING[16])
  Output: status (INT)
  Errors: TRANSACTION_INVALID, TMF_ERROR
```

### Asynchronous APIs (Event-Driven)

#### Audit Service Events
```
TRANSACTION_COMPLETED:
  Payload: transaction_id, account_id, amount, balance_after, timestamp
  
SECURITY_EVENT:
  Payload: event_type, account_id, terminal_id, details, timestamp
  
SESSION_EVENT:
  Payload: session_id, event_type, account_id, terminal_id, timestamp
```

## Data Flow Diagrams

### Primary Transaction Flow
```
[Hardware Service] --card_data--> [Session Service]
[Session Service] --auth_request--> [Hardware Service]
[Hardware Service] --pin_data--> [Session Service]
[Session Service] --verify_pin--> [Transaction Service]
[Transaction Service] --account_lookup--> [Account Service]
[Session Service] --transaction_request--> [Transaction Service]
[Transaction Service] --account_update--> [Account Service]
[Transaction Service] --audit_record--> [Audit Service]
[Session Service] --session_end--> [Hardware Service]
```

### Service Dependencies
```
Hardware Service
├── depends on: Session Service (session state)
├── depends on: Account Service (PIN verification)
└── depends on: Audit Service (security events)

Session Service  
├── depends on: Transaction Service (transaction processing)
├── depends on: Audit Service (session events)
└── depends on: Hardware Service (device control)

Transaction Service
├── depends on: Account Service (balance updates)
├── depends on: Audit Service (transaction logging)
└── depends on: Session Service (transaction context)

Account Service
├── depends on: Audit Service (account events)
└── no other service dependencies

Audit Service
└── no service dependencies (pure event sink)
```

### Critical Path Analysis
**Synchronous Critical Path:**
1. Card Insert → Session Creation
2. PIN Entry → PIN Verification  
3. Transaction Request → Balance Check
4. Transaction Processing → Account Update
5. Transaction Commit → Session Update

**Asynchronous Non-Critical Path:**
1. Audit Logging (can be eventual consistency)
2. EMS Event Publishing (best effort)
3. Compliance Reporting (batch processing)

## Service Deployment Considerations

### Data Consistency Requirements
- **Account Service**: Strong consistency required (ACID transactions)
- **Transaction Service**: Strong consistency required (financial accuracy)
- **Session Service**: Strong consistency required (security)
- **Audit Service**: Eventual consistency acceptable
- **Hardware Service**: Strong consistency for device state

### Scalability Patterns
- **Account Service**: Partition by account ID hash
- **Transaction Service**: Stateless processing, scale horizontally
- **Session Service**: Partition by terminal ID
- **Audit Service**: Append-only, scale by time partitioning
- **Hardware Service**: One instance per physical terminal

### Fault Tolerance
- **Circuit Breakers**: Between all synchronous service calls
- **Retry Policies**: Exponential backoff for transient failures
- **Bulkhead Pattern**: Isolate hardware failures from core processing
- **Saga Pattern**: For distributed transaction rollback

## Migration Strategy

### Phase 1: Extract Audit Service
- Lowest risk, no business logic dependencies
- Implement async event publishing from existing TAL modules
- Validate audit trail completeness

### Phase 2: Extract Account Service  
- Encapsulate database access layer
- Implement service API while maintaining TAL interface
- Gradual migration of account operations

### Phase 3: Extract Session Service
- Externalize session state management
- Implement distributed session store
- Migrate TMF transaction coordination

### Phase 4: Extract Transaction Service
- Extract business logic from TRANSACT.TAL
- Implement distributed transaction patterns
- Maintain ACID guarantees across services

### Phase 5: Extract Hardware Service
- Abstract hardware interfaces
- Implement device management APIs
- Enable multi-vendor hardware support

## Conclusion

The TAL module analysis reveals a well-structured system with clear domain boundaries that map naturally to microservices. The proposed decomposition maintains data consistency requirements while enabling independent scaling and deployment of each service domain.