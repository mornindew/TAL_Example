# TRANSACT Functional Requirements

## Overview
TRANSACT.TAL implements core banking transaction processing with ACID properties using NonStop TMF (Transaction Monitoring Facility).

## Business Logic

### ACID Transaction Processing
- All mutating operations wrapped in TMF transactions
- Follows BEGIN → READ_FOR_UPDATE → MUTATE → WRITE → COMMIT pattern
- Automatic rollback on any failure via ABORT_TMF_TRANSACTION
- Ensures data consistency across concurrent operations

### TMF Transaction Lifecycle
- BEGINTRANSACTION opens ACID transaction context
- ENDTRANSACTION commits all Enscribe updates
- ABORTTRANSACTION rolls back all updates since BEGIN
- Transaction tags track individual transaction contexts

### Business Rule Validation
- Amount validation (positive, within limits)
- Balance validation (sufficient funds for debits)
- Account status validation (not locked/closed)
- Transaction limit enforcement per business rules

### Account Balance Management
- Maintains both ledger balance and available balance
- Atomic updates to prevent race conditions
- Consistent balance calculations across operations
- Real-time balance tracking

### Audit Trail Generation
- Every transaction generates audit records
- Audit records written within same TMF transaction
- Ensures audit consistency with business data
- Supports regulatory compliance and forensics

## Procedures

### VERIFY_PIN
**Purpose**: Validates entered PIN against stored PIN block
**Business Logic**:
- Compares encrypted PIN blocks (HSM integration point)
- Checks account lock status before verification
- Returns specific error codes for different failure types
- Production uses Hardware Security Module for PIN verification

**Input Validation**:
- Account must exist in database
- Account must not be locked (status ≠ 2)

**Security Controls**:
- PIN comparison performed in secure boundary
- No plaintext PIN exposure in application layer

### DEBIT_ACCOUNT
**Purpose**: Withdraws specified amount from account
**Business Logic**:
- Validates amount > 0 and ≤ LIMIT_WITHDRAWAL_MAX
- Checks sufficient available balance
- Updates both balance and available_bal fields
- Generates withdrawal audit record

**TMF Transaction Flow**:
1. BEGIN_TMF_TRANSACTION
2. READ_ACCOUNT_FOR_UPDATE (with lock)
3. Validate sufficient funds
4. Update account balances
5. UPDATE_ACCOUNT_RECORD
6. WRITE_AUDIT_RECORD
7. COMMIT_TMF_TRANSACTION

**Error Handling**:
- ABORT on insufficient funds
- ABORT on database errors
- ABORT on TMF failures
- Comprehensive audit logging of failures

### CREDIT_ACCOUNT
**Purpose**: Deposits specified amount into account
**Business Logic**:
- Validates amount > 0 and ≤ LIMIT_DEPOSIT_MAX
- Increases both balance and available_bal fields
- Generates deposit audit record
- No balance validation required (credits always allowed)

**TMF Transaction Flow**:
1. BEGIN_TMF_TRANSACTION
2. READ_ACCOUNT_FOR_UPDATE (with lock)
3. Update account balances (add amount)
4. UPDATE_ACCOUNT_RECORD
5. WRITE_AUDIT_RECORD
6. COMMIT_TMF_TRANSACTION

### TRANSFER_FUNDS
**Purpose**: Atomic inter-account transfer
**Business Logic**:
- Validates amount > 0 and ≤ LIMIT_TRANSFER_MAX
- Locks BOTH source and destination accounts
- Debits source account, credits destination account
- Single TMF transaction ensures atomicity
- Generates separate audit records for debit and credit legs

**TMF Transaction Flow**:
1. BEGIN_TMF_TRANSACTION
2. READ_ACCOUNT_FOR_UPDATE (source account)
3. Validate sufficient funds in source
4. READ_ACCOUNT_FOR_UPDATE (destination account)
5. Update source account (subtract amount)
6. Update destination account (add amount)
7. UPDATE_ACCOUNT_RECORD (source)
8. UPDATE_ACCOUNT_RECORD (destination)
9. WRITE_AUDIT_RECORD (debit leg)
10. WRITE_AUDIT_RECORD (credit leg)
11. COMMIT_TMF_TRANSACTION

**Critical Business Rule**: Both account updates must succeed or both must fail

### GET_ACCOUNT_BALANCE
**Purpose**: Read-only balance inquiry
**Business Logic**:
- No TMF transaction required (read-only)
- Returns both ledger balance and available balance
- Consistent read from Enscribe key-sequenced file
- No locking required for balance inquiries

**Data Consistency**: Enscribe provides consistent reads at file level

## Business Rules

### Transaction Limits
- Withdrawal: ≤ $1,000.00 (LIMIT_WITHDRAWAL_MAX)
- Deposit: ≤ $50,000.00 (LIMIT_DEPOSIT_MAX)  
- Transfer: ≤ $25,000.00 (LIMIT_TRANSFER_MAX)

### Amount Validation
- All amounts must be positive (> 0)
- Amounts stored as FIXED(2) scaled by 100 (cents)
- Validation occurs before TMF transaction begins

### Account Status Rules
- Active accounts (status = 0): All operations allowed
- Frozen accounts (status = 1): No debits allowed
- Locked accounts (status = 2): No operations allowed
- Closed accounts (status = 3): No operations allowed

## Error Handling Patterns

### Pre-Transaction Validation
- Input validation before opening TMF transaction
- Reduces transaction overhead for invalid requests
- Early return with appropriate error codes

### Transaction Rollback
- Any failure after BEGIN_TMF_TRANSACTION triggers ABORT
- Automatic rollback of all Enscribe writes
- Consistent error logging for audit trail

### Audit Trail Integrity
- Audit records written within business transaction
- Ensures audit consistency with business data
- Failed transactions generate abort audit records

## Microservice Mapping
This module will become the **Transaction Service** responsible for:
- Core banking transaction processing
- Business rule enforcement
- ACID transaction management
- Financial audit trail generation