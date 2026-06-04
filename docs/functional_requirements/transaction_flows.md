# Transaction Flows and Error Handling

## Overview
This document describes the complete transaction flows from the TAL modules, including normal processing paths, error conditions, and recovery mechanisms.

## TMF Transaction Lifecycle

### ACID Properties
- **Atomicity**: All updates within a transaction succeed or all fail
- **Consistency**: Database remains in valid state before and after transaction
- **Isolation**: Concurrent transactions don't interfere with each other
- **Durability**: Committed changes survive system failures

### Transaction Pattern
All mutating operations follow this pattern:
1. **BEGIN_TMF_TRANSACTION** - Open transaction context
2. **READ_ACCOUNT_FOR_UPDATE** - Lock account record
3. **Validate** - Check business rules and constraints
4. **Mutate** - Update account balances and fields
5. **UPDATE_ACCOUNT_RECORD** - Write changes to database
6. **WRITE_AUDIT_RECORD** - Log transaction for audit trail
7. **COMMIT_TMF_TRANSACTION** - Make changes durable

### Error Recovery
- Any failure after BEGIN triggers **ABORT_TMF_TRANSACTION**
- All Enscribe writes are automatically rolled back
- Account remains in pre-transaction state
- Audit record written for failed transaction

## Card Insert Flow

### Normal Path
```
1. Terminal Controller → ATMSVR: MSG_CARD_INSERT
   - Input: card_data_msg with account_id, card_holder, card_type
   
2. ATMSVR → CARDPIN: PROCESS_CARD_INSERT
   - Validate account exists in database
   - Check account status (not closed/locked)
   
3. CARDPIN → DBACCESS: READ_ACCOUNT_RECORD
   - Lookup account by account_id
   - Return account details
   
4. CARDPIN → SESSION: SET_SESSION_ACCOUNT
   - Store account_id in session context
   - Advance state: IDLE → CARD_READ
   
5. CARDPIN → SESSION: ADVANCE_SESSION_STATE
   - Set state to PIN_ENTRY
   
6. CARDPIN → LOGGER: LOG_SESSION_START
   - Record session start event
   
7. ATMSVR → Terminal Controller: atm_reply_msg
   - Return: account_holder, account_type for display
   - Status: SUCCESS
```

### Error Conditions
- **Account Not Found**: STATUS_ERR_NOT_FOUND, eject card
- **Account Closed**: STATUS_ERR_ACCT_LOCKED, eject card
- **Database Error**: STATUS_ERR_FILE_IO, eject card
- **Invalid Card Data**: STATUS_ERR_TXN_ABORT, eject card

## PIN Entry Flow

### Normal Path
```
1. Terminal Controller → ATMSVR: MSG_PIN_ENTRY
   - Input: pin_entry_msg with encrypted pin_block
   
2. ATMSVR → CARDPIN: PROCESS_PIN_ENTRY
   - Validate EPP status (no hardware errors)
   
3. CARDPIN → TRANSACT: VERIFY_PIN
   - Compare encrypted PIN blocks
   - Check account lock status
   
4. On PIN Success:
   - CARDPIN → SESSION: RESET_PIN_ATTEMPTS
   - CARDPIN → SESSION: ADVANCE_SESSION_STATE (→ AUTHED)
   
5. ATMSVR → Terminal Controller: atm_reply_msg
   - Status: SUCCESS
   - pin_attempts_left: 3
```

### PIN Failure Path
```
1. TRANSACT: VERIFY_PIN returns STATUS_ERR_PIN_FAIL

2. CARDPIN → SESSION: INCREMENT_PIN_ATTEMPTS
   - Increment failure counter
   - Return new attempt count
   
3. CARDPIN → LOGGER: LOG_PIN_FAILURE
   - Log security event with attempt number
   
4. If attempts < MAX_PIN_ATTEMPTS:
   - ATMSVR → Terminal: STATUS_ERR_PIN_FAIL
   - pin_attempts_left: (3 - attempts)
   
5. If attempts >= MAX_PIN_ATTEMPTS:
   - CARDPIN → CARDPIN: LOCK_ACCOUNT
     * BEGIN_TMF_TRANSACTION
     * READ_ACCOUNT_FOR_UPDATE
     * Set acct_status = 2 (LOCKED)
     * UPDATE_ACCOUNT_RECORD
     * COMMIT_TMF_TRANSACTION
   - CARDPIN → LOGGER: LOG_ACCOUNT_LOCKED
   - ATMSVR → Terminal: STATUS_ERR_ACCT_LOCKED
   - Trigger card eject
```

### Error Conditions
- **EPP Hardware Error**: STATUS_ERR_TXN_ABORT, eject card
- **Account Not Found**: STATUS_ERR_NOT_FOUND, eject card
- **Database Error**: STATUS_ERR_FILE_IO, eject card
- **TMF Error**: STATUS_ERR_TMF, eject card

## Withdrawal Flow

### Normal Path
```
1. Terminal Controller → ATMSVR: MSG_WITHDRAW
   - Input: amount in cents (FIXED(2))
   
2. ATMSVR: Validate session state = AUTHED
   - If not authed: return STATUS_ERR_TXN_ABORT
   
3. ATMSVR → TRANSACT: DEBIT_ACCOUNT
   - Input: g_session.acct_id, amount
   
4. TRANSACT: Input validation
   - amount > 0
   - amount <= LIMIT_WITHDRAWAL_MAX ($1,000.00)
   
5. TRANSACT: TMF Transaction
   - BEGIN_TMF_TRANSACTION
   - READ_ACCOUNT_FOR_UPDATE (lock account)
   - Validate: amount <= available_bal
   - Update: balance -= amount, available_bal -= amount
   - UPDATE_ACCOUNT_RECORD
   - BUILD_AUDIT_REC (TXN_WITHDRAWAL)
   - WRITE_AUDIT_RECORD
   - COMMIT_TMF_TRANSACTION
   
6. TRANSACT → LOGGER: LOG_TXN_COMMIT
   - Log successful withdrawal
   
7. ATMSVR → Terminal Controller: atm_reply_msg
   - Status: SUCCESS
   - balance: new_balance
   - available: new_balance
   - reply_flags: receipt_ready = true
```

### Error Conditions
- **Invalid Amount**: STATUS_ERR_INVALID_AMT (≤ 0)
- **Limit Exceeded**: STATUS_ERR_LIMIT_EXCEED (> $1,000)
- **Insufficient Funds**: STATUS_ERR_INSUFF_FUNDS
- **Account Not Found**: STATUS_ERR_NOT_FOUND
- **Database Error**: STATUS_ERR_FILE_IO
- **TMF Error**: STATUS_ERR_TMF
- **Session Not Authenticated**: STATUS_ERR_TXN_ABORT

### Error Recovery
```
On any error after BEGIN_TMF_TRANSACTION:
1. TRANSACT: ABORT_TMF_TRANSACTION
   - Rollback all database changes
   - Release account lock
   
2. TRANSACT → LOGGER: LOG_TXN_ABORT
   - Log failure reason and account
   
3. Return appropriate error status to terminal
```

## Deposit Flow

### Normal Path
```
1. Terminal Controller → ATMSVR: MSG_DEPOSIT
   - Input: amount in cents
   
2. ATMSVR: Validate session state = AUTHED
   
3. ATMSVR → TRANSACT: CREDIT_ACCOUNT
   - Input: g_session.acct_id, amount
   
4. TRANSACT: Input validation
   - amount > 0
   - amount <= LIMIT_DEPOSIT_MAX ($50,000.00)
   
5. TRANSACT: TMF Transaction
   - BEGIN_TMF_TRANSACTION
   - READ_ACCOUNT_FOR_UPDATE
   - Update: balance += amount, available_bal += amount
   - UPDATE_ACCOUNT_RECORD
   - BUILD_AUDIT_REC (TXN_DEPOSIT)
   - WRITE_AUDIT_RECORD
   - COMMIT_TMF_TRANSACTION
   
6. TRANSACT → LOGGER: LOG_TXN_COMMIT
   
7. ATMSVR → Terminal: SUCCESS with new balance
```

### Error Conditions
- Same as withdrawal except no insufficient funds check
- Deposits always succeed if amount is valid and within limits

## Transfer Flow

### Normal Path
```
1. Terminal Controller → ATMSVR: MSG_TRANSFER
   - Input: dest_acct_id, amount
   
2. ATMSVR: Validate session state = AUTHED
   
3. ATMSVR → TRANSACT: TRANSFER_FUNDS
   - Input: src_acct_id, dest_acct_id, amount
   
4. TRANSACT: Input validation
   - amount > 0
   - amount <= LIMIT_TRANSFER_MAX ($25,000.00)
   
5. TRANSACT: Atomic Transfer Transaction
   - BEGIN_TMF_TRANSACTION (SINGLE transaction for both accounts)
   - READ_ACCOUNT_FOR_UPDATE (source account)
   - Validate: amount <= src_available_bal
   - READ_ACCOUNT_FOR_UPDATE (destination account)
   - Update source: balance -= amount, available_bal -= amount
   - Update destination: balance += amount, available_bal += amount
   - UPDATE_ACCOUNT_RECORD (source)
   - UPDATE_ACCOUNT_RECORD (destination)
   - BUILD_AUDIT_REC (TXN_TRANSFER_DR) - debit leg
   - WRITE_AUDIT_RECORD (debit)
   - BUILD_AUDIT_REC (TXN_TRANSFER_CR) - credit leg
   - WRITE_AUDIT_RECORD (credit)
   - COMMIT_TMF_TRANSACTION
   
6. TRANSACT → LOGGER: LOG_TXN_COMMIT
   
7. ATMSVR → Terminal: SUCCESS with source account new balance
```

### Critical Business Rule
**Both account updates must succeed or both must fail**
- Single TMF transaction ensures atomicity
- If either account update fails, entire transaction rolls back
- No partial transfers possible

### Error Conditions
- **Destination Not Found**: STATUS_ERR_NOT_FOUND
- **Insufficient Funds**: STATUS_ERR_INSUFF_FUNDS
- **Invalid Amount**: STATUS_ERR_INVALID_AMT
- **Limit Exceeded**: STATUS_ERR_LIMIT_EXCEED
- **Database Error**: STATUS_ERR_FILE_IO
- **TMF Error**: STATUS_ERR_TMF

### Deadlock Prevention
- Consistent lock ordering: always lock source account first
- Timeout on lock acquisition
- Automatic retry with exponential backoff

## Balance Inquiry Flow

### Normal Path
```
1. Terminal Controller → ATMSVR: MSG_BALANCE_INQUIRY
   
2. ATMSVR: Validate session state = AUTHED
   
3. ATMSVR → TRANSACT: GET_ACCOUNT_BALANCE
   - Input: g_session.acct_id
   
4. TRANSACT: Read-Only Operation
   - READ_ACCOUNT_RECORD (no lock needed)
   - Return: balance, available_bal
   
5. ATMSVR → Terminal: SUCCESS with balance info
   - balance: current ledger balance
   - available: available balance
   - reply_flags: receipt_ready = true
```

### Key Characteristics
- **No TMF Transaction**: Read-only operation
- **No Locking**: Consistent read from Enscribe
- **Fast Operation**: Minimal latency
- **No Side Effects**: Account state unchanged

### Error Conditions
- **Account Not Found**: STATUS_ERR_NOT_FOUND
- **Database Error**: STATUS_ERR_FILE_IO
- **Session Not Authenticated**: STATUS_ERR_TXN_ABORT

## Session End Flow

### Normal Path
```
1. Terminal Controller → ATMSVR: MSG_SESSION_END
   
2. ATMSVR → SESSION: END_SESSION
   
3. SESSION: Safety Check
   - If g_session.tmf_tag ≠ 0: ABORT_TMF_TRANSACTION
   
4. SESSION: Audit Trail
   - BUILD_AUDIT_REC (TXN_SESSION_END)
   - WRITE_AUDIT_RECORD (best effort, outside TMF)
   
5. SESSION: Cleanup
   - INIT_SESSION (reset all state to IDLE)
   
6. ATMSVR → CARDPIN: EJECT_CARD
   - Send eject command to terminal
   
7. ATMSVR → Terminal: SUCCESS
   - reply_flags: card_eject = true
```

### Safety Mechanisms
- **Automatic Transaction Abort**: Prevents orphaned transactions
- **Complete State Reset**: Ensures clean session for next customer
- **Audit Trail**: Records session termination
- **Physical Security**: Ensures card is returned

### Error Conditions
- **TMF Abort Error**: Logged but not fatal
- **Audit Write Error**: Logged but not fatal
- **Card Eject Error**: Logged but not fatal

## Error Recovery Patterns

### Transaction Rollback
```
On any error after BEGIN_TMF_TRANSACTION:
1. Call ABORT_TMF_TRANSACTION
2. All Enscribe writes are undone
3. All locks are released
4. Account returns to pre-transaction state
5. Log transaction abort event
6. Return appropriate error code
```

### Session Recovery
```
On session-level errors:
1. Call END_SESSION
2. Abort any pending transaction
3. Reset session state to IDLE
4. Eject card for customer safety
5. Log session termination
6. Prepare for next customer
```

### Database Recovery
```
On database errors:
1. Log error details for diagnosis
2. Abort current transaction if active
3. Attempt to close/reopen database files
4. If recovery fails, terminate process
5. PATHWAY will restart process automatically
```

### Hardware Recovery
```
On EPP/card reader errors:
1. Log hardware error details
2. Eject card immediately
3. End current session
4. Return hardware error to terminal
5. Terminal may attempt hardware reset
```

## Performance Considerations

### Transaction Optimization
- **Minimize Lock Duration**: Hold locks only during updates
- **Batch Operations**: Combine related updates in single transaction
- **Efficient Indexing**: Use primary keys for fast lookups
- **Connection Pooling**: Reuse database connections

### Concurrency Management
- **Record-Level Locking**: Minimize lock contention
- **Read-Only Optimization**: No locks for balance inquiries
- **Deadlock Prevention**: Consistent lock ordering
- **Timeout Handling**: Automatic retry on timeouts

### Audit Trail Optimization
- **Sequential Writes**: Optimal for time-based keys
- **Batch Commits**: Group audit writes when possible
- **Asynchronous Logging**: EMS events don't block transactions
- **Compression**: Archive old audit data

## Monitoring and Alerting

### Transaction Metrics
- **Success Rate**: Percentage of successful transactions
- **Response Time**: Average transaction processing time
- **Error Rate**: Frequency of different error types
- **Throughput**: Transactions per second

### Security Metrics
- **PIN Failure Rate**: Failed PIN attempts per hour
- **Account Lockouts**: Accounts locked per day
- **Session Anomalies**: Unusual session patterns
- **Fraud Indicators**: Suspicious transaction patterns

### System Health
- **Database Performance**: Query response times
- **TMF Performance**: Transaction commit times
- **Hardware Status**: EPP and card reader health
- **Network Latency**: Terminal communication delays