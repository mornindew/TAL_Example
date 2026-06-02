# Transaction Flow Diagrams

## TMF Transaction Pattern

All mutating operations in the TAL system follow a consistent ACID transaction pattern using TMF (Transaction Monitoring Facility):

```
BEGINTRANSACTION
├── Validation (business rules, limits)
├── READ_ACCOUNT_FOR_UPDATE (with lock)
├── Business logic processing
├── UPDATE_ACCOUNT_RECORD
├── WRITE_AUDIT_RECORD
└── ENDTRANSACTION (commit)
    └── On Error: ABORTTRANSACTION (rollback)
```

### TMF Lifecycle
The NonStop TMF (Transaction Monitoring Facility) provides ACID transaction properties:

1. **BEGINTRANSACTION**: Opens transaction context, returns transaction tag
2. **Enscribe Operations**: All file operations within transaction boundary
3. **ENDTRANSACTION**: Commits all changes atomically
4. **ABORTTRANSACTION**: Rolls back all changes on error (complete rollback)

**Key TMF Procedures**:
- `BEGIN_TMF_TRANSACTION(.status)` - Wrapper around BEGINTRANSACTION
- `COMMIT_TMF_TRANSACTION(.status)` - Wrapper around ENDTRANSACTION  
- `ABORT_TMF_TRANSACTION` - Wrapper around ABORTTRANSACTION (triggers rollback)

## Card Insert Flow

```mermaid
graph TD
    A[Card Inserted] --> B[Read Card Data]
    B --> C[Validate Account ID]
    C --> D{Account Exists?}
    D -->|No| E[Return NOT_FOUND]
    D -->|Yes| F{Account Status?}
    F -->|Closed/Locked| G[Return ACCT_LOCKED]
    F -->|Active| H[Set Session Account]
    H --> I[Advance to PIN_ENTRY State]
    I --> J[Log Session Start]
    J --> K[Return SUCCESS]
```

**Key Business Rules:**
- Account must exist in database
- Account status must be ACTIVE (not CLOSED/LOCKED)
- Session state advances to PIN_ENTRY on success
- All card insert events are logged for audit

## PIN Entry Flow

```mermaid
graph TD
    A[PIN Entered] --> B{EPP Status OK?}
    B -->|No| C[Return TXN_ABORT]
    B -->|Yes| D[Verify PIN Block]
    D --> E{PIN Valid?}
    E -->|Yes| F[Reset PIN Attempts]
    F --> G[Advance to AUTHED State]
    G --> H[Return SUCCESS]
    E -->|No| I[Increment PIN Attempts]
    I --> J{Attempts >= MAX?}
    J -->|No| K[Return PIN_FAIL]
    J -->|Yes| L[Lock Account]
    L --> M[Log Security Event]
    M --> N[Return ACCT_LOCKED]
```

**Key Business Rules:**
- Maximum 3 PIN attempts (MAX_PIN_ATTEMPTS = 3)
- Account locked after 3 failed attempts
- PIN verification uses HSM in production
- All PIN failures logged for fraud detection

## Withdrawal Flow

```mermaid
graph TD
    A[Withdrawal Request] --> B{Session AUTHED?}
    B -->|No| C[Return TXN_ABORT]
    B -->|Yes| D[Validate Amount]
    D --> E{Amount > 0?}
    E -->|No| F[Return INVALID_AMT]
    E -->|Yes| G{Amount <= LIMIT_WITHDRAWAL_MAX?}
    G -->|No| H[Return LIMIT_EXCEED]
    G -->|Yes| I[BEGINTRANSACTION]
    I --> J[READ_ACCOUNT_FOR_UPDATE]
    J --> K{Sufficient Funds?}
    K -->|No| L[ABORTTRANSACTION - Rollback]
    L --> M[Return INSUFF_FUNDS]
    K -->|Yes| N[Debit Account Balance]
    N --> O[UPDATE_ACCOUNT_RECORD]
    O --> P[WRITE_AUDIT_RECORD]
    P --> Q[ENDTRANSACTION]
    Q --> R[Return SUCCESS + New Balance]
```

**Key Business Rules:**
- Maximum withdrawal: $1,000.00 (LIMIT_WITHDRAWAL_MAX = 100000 cents)
- Amount must be positive
- Must have sufficient available balance
- All operations within single TMF transaction
- Complete audit trail maintained
- Automatic rollback on any error

## Deposit Flow

```mermaid
graph TD
    A[Deposit Request] --> B{Session AUTHED?}
    B -->|No| C[Return TXN_ABORT]
    B -->|Yes| D[Validate Amount]
    D --> E{Amount > 0?}
    E -->|No| F[Return INVALID_AMT]
    E -->|Yes| G{Amount <= LIMIT_DEPOSIT_MAX?}
    G -->|No| H[Return LIMIT_EXCEED]
    G -->|Yes| I[BEGINTRANSACTION]
    I --> J[READ_ACCOUNT_FOR_UPDATE]
    J --> K[Credit Account Balance]
    K --> L[UPDATE_ACCOUNT_RECORD]
    L --> M[WRITE_AUDIT_RECORD]
    M --> N[ENDTRANSACTION]
    N --> O[Return SUCCESS + New Balance]
```

**Key Business Rules:**
- Maximum deposit: $50,000.00 (LIMIT_DEPOSIT_MAX = 5000000 cents)
- Amount must be positive
- Immediate credit to available balance
- Complete audit trail maintained
- Automatic rollback on any error

## Transfer Flow

```mermaid
graph TD
    A[Transfer Request] --> B{Session AUTHED?}
    B -->|No| C[Return TXN_ABORT]
    B -->|Yes| D[Validate Amount]
    D --> E{Amount > 0?}
    E -->|No| F[Return INVALID_AMT]
    E -->|Yes| G{Amount <= LIMIT_TRANSFER_MAX?}
    G -->|No| H[Return LIMIT_EXCEED]
    G -->|Yes| I[BEGINTRANSACTION]
    I --> J[READ_ACCOUNT_FOR_UPDATE - Source]
    J --> K{Sufficient Funds?}
    K -->|No| L[ABORTTRANSACTION - Rollback]
    L --> M[Return INSUFF_FUNDS]
    K -->|Yes| N[READ_ACCOUNT_FOR_UPDATE - Dest]
    N --> O[Debit Source Account]
    O --> P[Credit Destination Account]
    P --> Q[UPDATE_ACCOUNT_RECORD - Source]
    Q --> R[UPDATE_ACCOUNT_RECORD - Dest]
    R --> S[WRITE_AUDIT_RECORD - Debit Leg]
    S --> T[WRITE_AUDIT_RECORD - Credit Leg]
    T --> U[ENDTRANSACTION]
    U --> V[Return SUCCESS + New Balance]
```

**Key Business Rules:**
- Maximum transfer: $25,000.00 (LIMIT_TRANSFER_MAX = 2500000 cents)
- Atomic operation - both accounts updated in single TMF transaction
- Dual record locking prevents deadlocks
- Separate audit records for debit and credit legs
- Source account must have sufficient funds
- Complete rollback if any step fails

## Balance Inquiry Flow

```mermaid
graph TD
    A[Balance Request] --> B{Session AUTHED?}
    B -->|No| C[Return TXN_ABORT]
    B -->|Yes| D[READ_ACCOUNT_RECORD]
    D --> E{Account Found?}
    E -->|No| F[Return NOT_FOUND]
    E -->|Yes| G[Return Balance + Available]
```

**Key Business Rules:**
- Read-only operation (no TMF transaction required)
- Returns both ledger balance and available balance
- No audit record written for inquiry
- Immediate response with current balances

## Session End Flow

```mermaid
graph TD
    A[Session End Request] --> B{Open TMF Transaction?}
    B -->|Yes| C[ABORTTRANSACTION - Rollback]
    B -->|No| D[WRITE_AUDIT_RECORD - Session End]
    C --> D
    D --> E[INIT_SESSION - Reset State]
    E --> F[EJECT_CARD]
    F --> G[Return SUCCESS]
```

**Key Business Rules:**
- Safety abort of any uncommitted transactions
- Session end audit record written
- Complete session state reset
- Card ejection command sent to terminal
- Always returns success (best effort cleanup)
- Automatic rollback of incomplete transactions

## Error Handling Patterns

### Transaction Rollback Pattern
```tal
IF error_condition THEN
BEGIN
  CALL ABORTTRANSACTION;  ! Triggers complete rollback
  CALL LOG_TXN_ABORT(error_code, account_id);
  .status := error_code;
  RETURN;
END;
```

### Validation Pattern
```tal
! Input validation before TMF transaction
IF amount <= 0 THEN
BEGIN
  CALL LOG_WARN("Invalid amount", msg_len);
  .status := STATUS_ERR_INVALID_AMT;
  RETURN;
END;
```

### Database Error Pattern
```tal
CALL READ_ACCOUNT_FOR_UPDATE(acct_id, acct_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORTTRANSACTION;  ! Automatic rollback of all changes
  CALL LOG_TXN_ABORT(db_status, acct_id);
  .status := db_status;
  RETURN;
END;
```

### TMF Error Recovery Pattern
```tal
CALL BEGIN_TMF_TRANSACTION(tmf_status);
IF tmf_status <> STATUS_SUCCESS THEN
BEGIN
  ! No rollback needed - transaction never started
  .status := STATUS_ERR_TMF;
  RETURN;
END;

! ... transaction operations ...

CALL COMMIT_TMF_TRANSACTION(tmf_status);
IF tmf_status <> STATUS_SUCCESS THEN
BEGIN
  ! TMF automatically performs rollback on commit failure
  .status := STATUS_ERR_TMF;
  RETURN;
END;
```

## Rollback Guarantees

The NonStop TMF system provides comprehensive rollback capabilities:

1. **Automatic Rollback**: Any ABORTTRANSACTION call automatically rolls back all Enscribe operations within the transaction boundary
2. **Complete Consistency**: All file updates, record locks, and index changes are rolled back atomically
3. **Isolation Preservation**: Other concurrent transactions see consistent state before and after rollback
4. **Durability Protection**: Committed transactions remain durable even if subsequent transactions rollback

These transaction flows preserve the critical business logic, security controls, and data integrity mechanisms required for financial transaction processing while providing clear patterns for modernization implementation.