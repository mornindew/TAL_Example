# Transaction Service Specification

## Overview
The Transaction Service encapsulates all core banking transaction logic extracted from TRANSACT.TAL. This service handles account debits, credits, transfers, PIN verification, and balance inquiries while maintaining ACID transaction guarantees.

## Business Rules

### Transaction Limits
- **LIMIT_WITHDRAWAL_MAX**: $1,000.00 (100,000 cents) - Maximum withdrawal amount per transaction
- **LIMIT_DEPOSIT_MAX**: $50,000.00 (5,000,000 cents) - Maximum deposit amount per transaction  
- **LIMIT_TRANSFER_MAX**: $25,000.00 (2,500,000 cents) - Maximum transfer amount per transaction

### PIN Verification Rules
- PIN verification must be performed before any transaction
- Maximum of 3 PIN attempts (MAX_PIN_ATTEMPTS) before account lockout
- In production, PIN verification occurs within HSM (Hardware Security Module)
- Account status must be ACTIVE (not FROZEN, LOCKED, or CLOSED)

### Insufficient Funds Rules
- Withdrawal amount must not exceed available balance
- Available balance considers pending holds and transactions
- Overdraft protection rules apply based on account flags

### ACID Transaction Requirements
- All mutating operations must execute within TMF (Transaction Monitoring Facility) transactions
- Read-lock-update pattern for account modifications
- Automatic rollback on any failure during transaction
- Audit trail written within same transaction for consistency

## Transaction Flows

### DEBIT_ACCOUNT Flow
1. **Input Validation**
   - Amount > 0
   - Amount <= LIMIT_WITHDRAWAL_MAX
2. **TMF Transaction Begin**
   - Open transaction context
3. **Account Lock & Read**
   - Read account record with exclusive lock
4. **Business Rule Validation**
   - Check available balance >= amount
5. **Account Update**
   - Decrease balance and available_bal by amount
   - Write updated record
6. **Audit Logging**
   - Write TXN_WITHDRAWAL audit record
7. **TMF Transaction Commit**
   - Commit all changes atomically

### CREDIT_ACCOUNT Flow
1. **Input Validation**
   - Amount > 0
   - Amount <= LIMIT_DEPOSIT_MAX
2. **TMF Transaction Begin**
3. **Account Lock & Read**
4. **Account Update**
   - Increase balance and available_bal by amount
5. **Audit Logging**
   - Write TXN_DEPOSIT audit record
6. **TMF Transaction Commit**

### TRANSFER_FUNDS Flow
1. **Input Validation**
   - Amount > 0
   - Amount <= LIMIT_TRANSFER_MAX
   - Source and destination accounts different
2. **TMF Transaction Begin** (Single transaction for both accounts)
3. **Source Account Processing**
   - Lock and read source account
   - Validate sufficient funds
   - Debit source account
4. **Destination Account Processing**
   - Lock and read destination account
   - Credit destination account
5. **Audit Logging**
   - Write TXN_TRANSFER_DR audit record (debit leg)
   - Write TXN_TRANSFER_CR audit record (credit leg)
6. **TMF Transaction Commit** (Atomic commit of both updates)

### VERIFY_PIN Flow
1. **Account Lookup**
   - Read account record (no lock needed)
2. **Account Status Check**
   - Verify account not locked (status != 2)
3. **PIN Comparison**
   - Compare entered PIN against stored PIN block
   - Production: Use HSM TANDEM_HSM_VERIFY_PIN
4. **Result Return**
   - STATUS_SUCCESS or STATUS_ERR_PIN_FAIL

### GET_ACCOUNT_BALANCE Flow
1. **Account Read**
   - Read account record (no TMF transaction needed)
2. **Balance Return**
   - Return both ledger balance and available balance
   - STATUS_ERR_NOT_FOUND if account doesn't exist

## Error Handling

### Status Codes
- **STATUS_SUCCESS**: Operation completed successfully
- **STATUS_ERR_INVALID_AMT**: Invalid amount (zero, negative, or malformed)
- **STATUS_ERR_INSUFF_FUNDS**: Insufficient available balance
- **STATUS_ERR_LIMIT_EXCEED**: Amount exceeds transaction limit
- **STATUS_ERR_PIN_FAIL**: PIN verification failed
- **STATUS_ERR_ACCT_LOCKED**: Account locked due to PIN failures
- **STATUS_ERR_NOT_FOUND**: Account not found
- **STATUS_ERR_TMF**: TMF transaction system error

### Error Recovery
- All TMF transaction failures trigger automatic rollback
- Audit records written for both successful and failed transactions
- Comprehensive logging for troubleshooting and compliance

## Data Consistency Patterns

### ACID Compliance
- **Atomicity**: All-or-nothing transaction execution
- **Consistency**: Business rules enforced at transaction boundaries
- **Isolation**: Record-level locking prevents concurrent modification
- **Durability**: TMF ensures committed changes survive system failures

### Audit Trail
- Every transaction generates audit records within same TMF transaction
- Audit records include timestamp, amounts, balances, and status codes
- Immutable audit log for regulatory compliance and reconciliation

## Performance Considerations

### Locking Strategy
- Minimal lock duration using read-lock-update pattern
- Account locks released immediately after TMF commit/abort
- No cross-account deadlocks due to consistent ordering

### Scalability
- Stateless transaction processing
- Horizontal scaling through process replication
- Database partitioning by account ID ranges