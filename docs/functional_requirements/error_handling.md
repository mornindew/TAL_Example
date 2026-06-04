# Error Handling and Recovery Patterns

## Overview
This document describes the comprehensive error handling patterns from the TAL modules, including error code mapping, transaction rollback mechanisms, session recovery, and audit trail management for error conditions.

## Error Code Mapping

### Core Status Codes (from ATMDEF.TAL)

#### Success
- **STATUS_SUCCESS (0)**: Operation completed successfully

#### Business Logic Errors
- **STATUS_ERR_INVALID_AMT (1)**: Amount is zero, negative, or malformed
- **STATUS_ERR_INSUFF_FUNDS (2)**: Available balance < requested amount  
- **STATUS_ERR_LIMIT_EXCEED (3)**: Amount exceeds per-transaction limit
- **STATUS_ERR_NO_DEST (4)**: Transfer destination not specified
- **STATUS_ERR_NOT_FOUND (5)**: Enscribe key lookup returned no record

#### System Errors
- **STATUS_ERR_TXN_ABORT (6)**: TMF transaction was aborted
- **STATUS_ERR_PIN_FAIL (7)**: PIN verification failed
- **STATUS_ERR_ACCT_LOCKED (8)**: Account locked due to max PIN attempts
- **STATUS_ERR_FILE_IO (9)**: Enscribe file I/O error
- **STATUS_ERR_TMF (10)**: TMF BEGINTRANSACTION/ENDTRANSACTION fault

### Error Severity Classification

#### Critical Errors (System Termination)
- **STATUS_ERR_FILE_IO**: Database unavailable
- **STATUS_ERR_TMF**: Transaction system failure
- Process termination required, PATHWAY restart

#### Recoverable Errors (Transaction Abort)
- **STATUS_ERR_INVALID_AMT**: Input validation failure
- **STATUS_ERR_INSUFF_FUNDS**: Business rule violation
- **STATUS_ERR_LIMIT_EXCEED**: Business rule violation
- **STATUS_ERR_NOT_FOUND**: Data not found
- Transaction rollback, session continues

#### Security Errors (Session Termination)
- **STATUS_ERR_PIN_FAIL**: Authentication failure
- **STATUS_ERR_ACCT_LOCKED**: Security lockout
- **STATUS_ERR_TXN_ABORT**: Session state violation
- Session termination, card eject

## Transaction Rollback Patterns

### TMF Transaction Lifecycle Error Handling

#### Pre-Transaction Validation
```
PROC DEBIT_ACCOUNT example:

! Input validation BEFORE opening TMF transaction
IF amount <= 0 THEN
BEGIN
  CALL LOG_WARN("DEBIT rejected: invalid amount", 29);
  .status := STATUS_ERR_INVALID_AMT;
  RETURN;  ! Early return, no transaction opened
END;

IF amount > LIMIT_WITHDRAWAL_MAX THEN
BEGIN
  CALL LOG_WARN("DEBIT rejected: exceeds withdrawal limit", 38);
  .status := STATUS_ERR_LIMIT_EXCEED;
  RETURN;  ! Early return, no transaction opened
END;
```

**Benefits**:
- Reduces transaction overhead for invalid requests
- Prevents unnecessary database locks
- Faster error response to customer

#### Transaction Error Pattern
```
! Open TMF transaction
CALL BEGIN_TMF_TRANSACTION(tmf_status);
IF tmf_status <> STATUS_SUCCESS THEN
BEGIN
  .status := STATUS_ERR_TMF;
  RETURN;  ! Cannot proceed without transaction
END;

! Lock account record
CALL READ_ACCOUNT_FOR_UPDATE(acct_id, acct_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;  ! Rollback
  CALL LOG_TXN_ABORT(db_status, acct_id);
  .status := db_status;
  RETURN;
END;

! Business rule validation
IF amount > acct_buf.available_bal THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;  ! Rollback
  CALL LOG_TXN_ABORT(STATUS_ERR_INSUFF_FUNDS, acct_id);
  .status := STATUS_ERR_INSUFF_FUNDS;
  RETURN;
END;

! Update account
CALL UPDATE_ACCOUNT_RECORD(acct_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;  ! Rollback
  CALL LOG_TXN_ABORT(db_status, acct_id);
  .status := db_status;
  RETURN;
END;

! Commit transaction
CALL COMMIT_TMF_TRANSACTION(tmf_status);
IF tmf_status <> STATUS_SUCCESS THEN
BEGIN
  .status := STATUS_ERR_TMF;
  RETURN;
END;
```

#### Automatic Rollback Guarantees
- **ABORT_TMF_TRANSACTION** undoes ALL Enscribe writes since BEGIN
- Account balances restored to pre-transaction values
- All record locks released immediately
- Database remains in consistent state
- No partial updates possible

### Transfer Transaction Error Handling

#### Atomic Two-Account Updates
```
PROC TRANSFER_FUNDS error handling:

! Single TMF transaction for BOTH accounts
CALL BEGIN_TMF_TRANSACTION(tmf_status);

! Lock source account
CALL READ_ACCOUNT_FOR_UPDATE(src_acct_id, src_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;  ! No partial transfer
  .status := db_status;
  RETURN;
END;

! Lock destination account  
CALL READ_ACCOUNT_FOR_UPDATE(dst_acct_id, dst_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;  ! No partial transfer
  .status := db_status;
  RETURN;
END;

! Update both accounts or neither
! Any failure after this point aborts BOTH updates
```

**Critical Business Rule**: Transfer operations are atomic
- Both account updates succeed OR both fail
- No possibility of debiting source without crediting destination
- Single TMF transaction ensures atomicity

## Session Recovery Patterns

### Session State Validation
```
From ATMSVR.TAL handlers:

! Guard: must be in authenticated state for transactions
IF g_session.session_state <> STATE_AUTHED THEN
BEGIN
  .rep.status := STATUS_ERR_TXN_ABORT;
  RETURN;  ! Reject transaction, maintain session
END;
```

### Session Termination on Security Errors
```
From CARDPIN.TAL PIN processing:

! Maximum PIN attempts reached
IF new_attempt_count >= MAX_PIN_ATTEMPTS THEN
BEGIN
  CALL LOCK_ACCOUNT(g_session.acct_id);
  CALL LOG_ACCOUNT_LOCKED(g_session.acct_id);
  CALL END_SESSION(status);  ! Terminate session
  CALL EJECT_CARD;           ! Physical security
  .status := STATUS_ERR_ACCT_LOCKED;
  RETURN;
END;
```

### Session Cleanup on Errors
```
PROC END_SESSION safety mechanisms:

! Safety: abort any uncommitted transaction
IF g_session.tmf_tag <> 0 THEN
  CALL ABORT_TMF_TRANSACTION;

! Write session end audit (best effort)
CALL BUILD_AUDIT_REC(TXN_SESSION_END, ...);
CALL WRITE_AUDIT_RECORD(arec, db_status);

! Reset all session state
CALL INIT_SESSION;
```

**Session Recovery Principles**:
- Always abort pending transactions on session end
- Complete audit trail even for abnormal termination
- Reset session state for next customer
- Physical security (card eject) on security violations

## Audit Trail on Errors

### Transaction Abort Logging
```
PROC LOG_TXN_ABORT pattern:

CALL LOG_TXN_ABORT(reason_code, acct_id);

! Generates both:
! 1. EMS event for real-time monitoring
! 2. Audit record for persistent trail (if possible)
```

### Security Event Audit
```
PIN failure audit trail:

! Log to EMS for immediate alerting
CALL LOG_PIN_FAILURE(acct_id, attempt_num);

! Write audit record for investigation
CALL BUILD_AUDIT_REC(TXN_SESSION_START,
                     acct_id,
                     "        ",
                     0, 0,
                     STATUS_ERR_PIN_FAIL,  ! Error status
                     arec);
CALL WRITE_AUDIT_RECORD(arec, db_status);
```

### Account Lockout Audit
```
Account lockout generates:

! Immediate EMS alert
CALL WRITE_EMS_EVENT(EMS_ACCT_LOCK, EMS_SEV_ERROR, msg, msg_len);

! Persistent audit record
CALL BUILD_AUDIT_REC(TXN_SESSION_END,
                     acct_id,
                     "        ",
                     0, 0,
                     STATUS_ERR_ACCT_LOCKED,
                     arec);
```

### Error Audit Principles
- **Dual Logging**: EMS for real-time + audit file for persistence
- **Complete Context**: Account, terminal, timestamp, error reason
- **Security Focus**: All authentication failures logged
- **Non-Blocking**: Audit failures don't abort business transactions

## Hardware Error Handling

### EPP (Encrypted PIN Pad) Errors
```
From CARDPIN.TAL:

! EPP hardware error codes
! 0=OK  1=timeout  2=cancel  3=tamper

IF .pin_msg.epp_status <> 0 THEN
BEGIN
  CALL LOG_WARN("PIN ENTRY: EPP reported hardware error", 37);
  .status := STATUS_ERR_TXN_ABORT;
  ! Triggers session termination and card eject
  RETURN;
END;
```

**EPP Error Response**:
- **Timeout**: Customer took too long entering PIN
- **Cancel**: Customer pressed cancel button  
- **Tamper**: Physical tampering detected
- All EPP errors result in immediate session termination

### Card Reader Errors
```
Card validation in PROCESS_CARD_INSERT:

! Account not found in database
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL LOG_WARN("CARD INSERT: account not found in database", 41);
  .status := STATUS_ERR_NOT_FOUND;
  ! Triggers card eject
  RETURN;
END;

! Account is closed
IF acct_buf.acct_status = 3 THEN
BEGIN
  CALL LOG_WARN("CARD INSERT: account is closed", 29);
  .status := STATUS_ERR_ACCT_LOCKED;
  ! Triggers card eject
  RETURN;
END;
```

### Database Connection Errors
```
From DBACCESS.TAL file operations:

CALL FILE_OPEN_(ACCT_FILE_NAME, ..., error_detail);
IF error_detail <> 0 THEN
BEGIN
  .status := STATUS_ERR_FILE_IO;
  ! Critical error - process cannot continue
  RETURN;
END;
```

**Database Error Recovery**:
- **File Open Errors**: Process termination (PATHWAY restart)
- **Read Errors**: Transaction abort, session continues
- **Write Errors**: Transaction abort, session continues
- **Lock Timeout**: Transaction abort, automatic retry

## Error Propagation Patterns

### Layered Error Handling
```
Error flow through system layers:

ATMSVR (Gateway)
  ↓ Calls procedure
TRANSACT/CARDPIN/etc (Business Logic)
  ↓ Calls database
DBACCESS (Data Layer)
  ↓ Returns error
TRANSACT (Business Logic)
  ↓ Handles error, logs, returns status
ATMSVR (Gateway)
  ↓ Maps to reply message
Terminal Controller
```

### Error Context Preservation
```
Each layer adds context:

! DBACCESS: Technical error
.status := STATUS_ERR_FILE_IO;

! TRANSACT: Business context
CALL LOG_TXN_ABORT(STATUS_ERR_FILE_IO, acct_id);

! ATMSVR: Customer-facing response
.rep.status := STATUS_ERR_FILE_IO;
! Terminal displays appropriate message
```

## Recovery Strategies

### Automatic Recovery
- **TMF Rollback**: Automatic on any transaction error
- **Session Reset**: Automatic on security violations
- **Process Restart**: PATHWAY restarts failed processes
- **Connection Retry**: Automatic database reconnection

### Manual Recovery
- **Account Unlock**: Administrative procedure for locked accounts
- **Database Repair**: DBA intervention for file corruption
- **Hardware Reset**: Terminal maintenance for EPP/reader errors
- **Audit Investigation**: Security team review of fraud patterns

### Graceful Degradation
- **EMS Unavailable**: Continue with local logging only
- **Audit File Full**: Continue transactions, alert operations
- **Secondary Systems**: Core banking continues if monitoring fails
- **Performance Degradation**: Reduce transaction limits if needed

## Error Monitoring and Alerting

### Real-Time Monitoring
```
EMS event severity levels:

! INFO (0): Normal operations
CALL WRITE_EMS_EVENT(EMS_ATM_INFO, EMS_SEV_INFO, ...);

! WARN (4): Unusual conditions  
CALL WRITE_EMS_EVENT(EMS_PIN_FAIL, EMS_SEV_WARN, ...);

! ERROR (8): Critical conditions
CALL WRITE_EMS_EVENT(EMS_ACCT_LOCK, EMS_SEV_ERROR, ...);
```

### Alert Escalation
- **INFO**: Logged for analysis, no immediate action
- **WARN**: Monitored for patterns, may trigger investigation
- **ERROR**: Immediate notification to operations team

### Pattern Detection
- **PIN Failure Patterns**: Multiple failures across terminals
- **Account Lockout Spikes**: Potential fraud attack
- **Database Error Clusters**: System health issues
- **Transaction Abort Trends**: Business rule violations

## Error Testing and Validation

### Error Injection Testing
- **Database Failures**: Simulate file I/O errors
- **TMF Failures**: Test transaction abort scenarios
- **Hardware Failures**: Simulate EPP/card reader errors
- **Network Failures**: Test terminal communication errors

### Recovery Testing
- **Transaction Rollback**: Verify complete rollback
- **Session Recovery**: Test session state cleanup
- **Process Restart**: Verify PATHWAY restart behavior
- **Data Consistency**: Verify no partial updates

### Audit Trail Validation
- **Error Completeness**: All errors generate audit records
- **Timing Accuracy**: Error timestamps match business events
- **Context Preservation**: Full error context captured
- **Regulatory Compliance**: Audit meets compliance requirements

## Microservice Error Handling

### Service-to-Service Errors
- **Circuit Breaker**: Prevent cascade failures
- **Retry Logic**: Automatic retry with exponential backoff
- **Timeout Handling**: Fail fast on unresponsive services
- **Fallback Mechanisms**: Graceful degradation strategies

### Distributed Transaction Errors
- **Saga Pattern**: Compensating transactions for rollback
- **Event Sourcing**: Replay events for recovery
- **Idempotency**: Safe retry of operations
- **Eventual Consistency**: Accept temporary inconsistency

### Error Correlation
- **Trace IDs**: Correlate errors across services
- **Structured Logging**: Consistent error format
- **Centralized Monitoring**: Aggregate error metrics
- **Root Cause Analysis**: Trace errors to source