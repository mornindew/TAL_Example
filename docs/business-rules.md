# Business Rules Extracted from TAL Modules

## Transaction Limits

### Withdrawal Limits
- **Maximum Withdrawal**: $1,000.00 (LIMIT_WITHDRAWAL_MAX = 100000 cents)
- **Minimum Withdrawal**: Must be greater than $0.00
- **Validation**: Amount must be positive and within available balance
- **Source**: TRANSACT.TAL - PROC DEBIT_ACCOUNT

### Deposit Limits  
- **Maximum Deposit**: $50,000.00 (LIMIT_DEPOSIT_MAX = 5000000 cents)
- **Minimum Deposit**: Must be greater than $0.00
- **Validation**: Amount must be positive
- **Source**: TRANSACT.TAL - PROC CREDIT_ACCOUNT

### Transfer Limits
- **Maximum Transfer**: $25,000.00 (LIMIT_TRANSFER_MAX = 2500000 cents)
- **Minimum Transfer**: Must be greater than $0.00
- **Validation**: Amount must be positive and within source account available balance
- **Atomicity**: Both debit and credit operations within single TMF transaction
- **Source**: TRANSACT.TAL - PROC TRANSFER_FUNDS

## PIN Validation Rules

### PIN Attempt Limits
- **Maximum Attempts**: 3 attempts per session (MAX_PIN_ATTEMPTS = 3)
- **Lockout Behavior**: Account automatically locked after 3 failed attempts
- **Reset Condition**: PIN attempt counter reset on successful authentication
- **Source**: CARDPIN.TAL - PROC PROCESS_PIN_ENTRY

### PIN Verification Process
- **Format**: 4-digit numeric PIN
- **Encryption**: ISO-0 PIN block format with HSM encryption (production)
- **Comparison**: Direct byte comparison in demo mode
- **Security**: PIN never stored or transmitted in plaintext
- **Source**: TRANSACT.TAL - PROC VERIFY_PIN

### Account Locking Rules
- **Trigger**: 3 consecutive failed PIN attempts
- **Status Change**: Account status set to 2 (LOCKED)
- **PIN Counter**: Set to MAX_PIN_ATTEMPTS
- **Audit**: Security event logged to EMS and audit trail
- **Recovery**: Manual unlock required (not implemented in demo)
- **Source**: CARDPIN.TAL - PROC LOCK_ACCOUNT

## Account Status Rules

### Account Status Values
- **0 = ACTIVE**: Normal operational status, all transactions allowed
- **1 = FROZEN**: Temporary restriction, specific business rules apply
- **2 = LOCKED**: Security lockout, no transactions allowed
- **3 = CLOSED**: Permanently closed, no transactions allowed
- **Source**: ATMDEF.TAL - account_rec structure

### Status Validation Rules
- **Card Insert**: Only ACTIVE accounts can initiate sessions
- **Transaction Processing**: All transactions require ACTIVE status
- **PIN Verification**: LOCKED accounts reject all PIN attempts
- **Session Management**: Non-ACTIVE accounts trigger immediate session termination
- **Source**: CARDPIN.TAL - PROC PROCESS_CARD_INSERT

## Session State Rules

### Session State Machine
```
STATE_IDLE (0) → STATE_CARD_READ (1) → STATE_PIN_ENTRY (2) → STATE_AUTHED (3)
                                                                      ↓
STATE_SESSION_END (8) ← STATE_RECEIPT (7) ← STATE_TXN_CONFIRM (6) ← STATE_TXN_AMOUNT (5) ← STATE_TXN_SELECT (4)
```

### State Transition Rules
- **Card Insert**: IDLE → CARD_READ (account validation required)
- **PIN Entry**: CARD_READ → PIN_ENTRY (valid card required)
- **Authentication**: PIN_ENTRY → AUTHED (successful PIN verification)
- **Transaction**: AUTHED → TXN_SELECT → TXN_AMOUNT → TXN_CONFIRM
- **Completion**: TXN_CONFIRM → RECEIPT → SESSION_END → IDLE
- **Error Handling**: Any error state → SESSION_END → IDLE
- **Source**: SESSION.TAL - session state management

### Session Security Rules
- **Authentication Required**: All financial transactions require AUTHED state
- **Session Timeout**: Automatic termination after inactivity (implementation dependent)
- **Single Session**: One active session per terminal
- **State Validation**: Each request validates current session state
- **Source**: ATMSVR.TAL - request handlers

## Error Handling Rules

### Transaction Error Handling
- **Validation Errors**: Checked before TMF transaction begins
- **Database Errors**: Trigger immediate TMF transaction abort
- **Business Rule Violations**: Return specific error codes without TMF transaction
- **System Errors**: Log to EMS and return generic error codes
- **Source**: TRANSACT.TAL - all transaction procedures

### TMF Transaction Rules
- **ACID Properties**: All mutating operations use TMF for Atomicity, Consistency, Isolation, Durability
- **Error Recovery**: Any error during transaction triggers ABORT_TMF_TRANSACTION
- **Rollback Behavior**: All Enscribe writes rolled back on abort
- **Commit Requirement**: Explicit COMMIT_TMF_TRANSACTION required for durability
- **Source**: SESSION.TAL - TMF wrapper procedures

### Error Code Hierarchy
```tal
STATUS_SUCCESS          = 0   ! Operation completed successfully
STATUS_ERR_INVALID_AMT  = 1   ! Amount validation failure
STATUS_ERR_INSUFF_FUNDS = 2   ! Business rule violation
STATUS_ERR_LIMIT_EXCEED = 3   ! Business rule violation  
STATUS_ERR_NO_DEST      = 4   ! Input validation failure
STATUS_ERR_NOT_FOUND    = 5   ! Database lookup failure
STATUS_ERR_TXN_ABORT    = 6   ! Transaction system failure
STATUS_ERR_PIN_FAIL     = 7   ! Authentication failure
STATUS_ERR_ACCT_LOCKED  = 8   ! Security policy enforcement
STATUS_ERR_FILE_IO      = 9   ! Database system failure
STATUS_ERR_TMF          = 10  ! Transaction system failure
```

### Audit and Logging Rules
- **All Transactions**: Every transaction attempt logged to audit trail
- **Security Events**: PIN failures and account lockouts logged to EMS
- **Error Events**: All error conditions logged with context
- **Success Events**: Transaction commits logged with full details
- **Compliance**: Complete audit trail for regulatory requirements
- **Source**: LOGGER.TAL - audit and EMS logging

## Data Validation Rules

### Amount Validation
- **Positive Values**: All transaction amounts must be > 0
- **Precision**: FIXED(2) format with cent precision (scaled by 100)
- **Range Checking**: Amounts validated against transaction-specific limits
- **Overflow Protection**: Implicit in FIXED(2) data type
- **Source**: TRANSACT.TAL - amount validation in all procedures

### Account ID Validation
- **Format**: 8-byte ASCII string, right-padded with spaces
- **Existence Check**: Account must exist in ACCOUNTS file
- **Status Check**: Account must be in valid status for operation
- **Key Lookup**: Exact key match required for all operations
- **Source**: DBACCESS.TAL - READ_ACCOUNT_RECORD

### Message Validation
- **Sequence Numbers**: Duplicate detection via msg_seq field
- **Message Types**: Valid MSG_* literal required
- **Terminal ID**: Must match registered terminal
- **Field Validation**: Type-specific field validation per message
- **Source**: ATMSVR.TAL - DISPATCH_REQUEST

## Concurrency and Locking Rules

### Record Locking
- **Update Operations**: READ_ACCOUNT_FOR_UPDATE acquires exclusive lock
- **Lock Duration**: Held until TMF transaction commit or abort
- **Deadlock Prevention**: Consistent lock ordering (source before destination)
- **Lock Release**: Automatic on transaction completion
- **Source**: DBACCESS.TAL - READ_ACCOUNT_FOR_UPDATE

### Transaction Isolation
- **Read Consistency**: Enscribe provides read consistency at file level
- **Write Isolation**: TMF ensures write isolation across transactions
- **Concurrent Access**: Multiple readers, exclusive writers per record
- **Serialization**: TMF provides serializable transaction isolation
- **Source**: TMF system integration throughout TRANSACT.TAL

## Audit and Compliance Rules

### Audit Trail Requirements
- **Complete Coverage**: Every transaction attempt recorded
- **Immutable Records**: Audit records never updated, only appended
- **Timestamp Precision**: Microsecond timestamps for ordering
- **Unique Keys**: Julian timestamp + sequence number ensures uniqueness
- **Source**: DBACCESS.TAL - BUILD_AUDIT_REC

### Regulatory Compliance
- **Transaction Limits**: Configurable limits for regulatory compliance
- **Security Logging**: PIN failures and lockouts for fraud detection
- **Data Retention**: Audit trail preserved for regulatory periods
- **Access Control**: Account lockout mechanisms for security
- **Source**: System-wide audit and security mechanisms

## Business Logic Preservation Requirements

### Critical Business Rules for Modernization
1. **Transaction Atomicity**: ACID properties must be preserved
2. **Security Controls**: PIN validation and lockout mechanisms
3. **Audit Integrity**: Complete transaction audit trail
4. **Business Limits**: Configurable transaction limits
5. **Error Handling**: Comprehensive error codes and recovery
6. **Session Management**: Secure session state transitions
7. **Concurrency Control**: Record locking and isolation
8. **Data Validation**: Input validation and business rule enforcement

### Implementation Patterns
- **Validation First**: Business rule validation before transaction processing
- **Atomic Operations**: All-or-nothing transaction semantics
- **Comprehensive Logging**: Audit trail for all operations
- **Graceful Degradation**: Error handling with appropriate user feedback
- **Security by Design**: Authentication and authorization at every step

These business rules form the core requirements that must be preserved during modernization to maintain the security, reliability, and compliance characteristics of the original TAL implementation.