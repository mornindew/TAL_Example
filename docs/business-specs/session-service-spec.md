# Session Service Specification

## Overview
The Session Service manages ATM session state and TMF transaction lifecycle, extracted from SESSION.TAL. This service maintains session context, handles state transitions, and provides transaction management wrappers for the NonStop TMF system.

## Session State Management

### Session States
- **STATE_IDLE**: Initial state, no card inserted
- **STATE_CARD_READ**: Card inserted and read, awaiting PIN
- **STATE_PIN_ENTRY**: PIN entry in progress
- **STATE_AUTHED**: PIN verified, user authenticated
- **STATE_TXN_SELECT**: Transaction type selection menu
- **STATE_TXN_AMOUNT**: Amount entry for transaction
- **STATE_TXN_CONFIRM**: Transaction confirmation screen
- **STATE_RECEIPT**: Receipt printing/display
- **STATE_SESSION_END**: Session termination

### State Transition Rules
1. **IDLE → CARD_READ**: Card insertion triggers account ID capture
2. **CARD_READ → PIN_ENTRY**: PIN prompt displayed
3. **PIN_ENTRY → AUTHED**: Successful PIN verification
4. **PIN_ENTRY → IDLE**: Failed PIN (after MAX_PIN_ATTEMPTS)
5. **AUTHED → TXN_SELECT**: Main menu display
6. **TXN_SELECT → TXN_AMOUNT**: Transaction type selected
7. **TXN_AMOUNT → TXN_CONFIRM**: Amount entered and validated
8. **TXN_CONFIRM → RECEIPT**: Transaction executed successfully
9. **Any State → SESSION_END**: Timeout, cancel, or error
10. **SESSION_END → IDLE**: Session cleanup completed

### Session Data Structure
```
session_rec {
  acct_id[8]           // Authenticated account ID
  session_state        // Current STATE_* value
  pin_attempts         // Failed PIN attempt counter (0-3)
  tmf_tag              // Active TMF transaction identifier
  pending_amount       // Staged transaction amount
  xfer_dest[8]         // Transfer destination account ID
  session_start_ts     // Session start timestamp
  terminal_id          // ATM terminal identifier
  session_flags        // Session attribute bit field
}
```

## TMF Transaction Lifecycle

### Transaction Management Functions

#### BEGIN_TMF_TRANSACTION
- **Purpose**: Opens ACID transaction context on NonStop kernel
- **Implementation**: Wrapper around BEGINTRANSACTION built-in
- **Behavior**: 
  - Returns transaction tag for subsequent operations
  - Stores tag in session.tmf_tag
  - All subsequent Enscribe operations participate in transaction
- **Error Handling**: Returns STATUS_ERR_TMF on failure

#### COMMIT_TMF_TRANSACTION  
- **Purpose**: Commits all changes made since BEGIN_TMF_TRANSACTION
- **Implementation**: Wrapper around ENDTRANSACTION built-in
- **Behavior**:
  - Makes all Enscribe writes durable
  - Releases all record locks
  - Clears session.tmf_tag
- **Error Handling**: Returns STATUS_ERR_TMF on commit failure

#### ABORT_TMF_TRANSACTION
- **Purpose**: Rolls back all changes made since BEGIN_TMF_TRANSACTION
- **Implementation**: Wrapper around ABORTTRANSACTION built-in
- **Behavior**:
  - Undoes all Enscribe writes in transaction
  - Releases all record locks
  - Always clears session.tmf_tag
- **Error Handling**: No return value - always succeeds

### Transaction Patterns

#### Standard Transaction Pattern
```
1. BEGIN_TMF_TRANSACTION
2. READ_ACCOUNT_FOR_UPDATE (locks record)
3. Validate business rules
4. UPDATE_ACCOUNT_RECORD
5. WRITE_AUDIT_RECORD
6. COMMIT_TMF_TRANSACTION (or ABORT on any error)
```

#### Error Recovery Pattern
```
IF any_operation_fails THEN
  CALL ABORT_TMF_TRANSACTION
  CALL LOG_TXN_ABORT(error_code, account_id)
  RETURN error_status
END
```

## PIN Attempt Management

### PIN Failure Tracking
- **MAX_PIN_ATTEMPTS**: 3 attempts before account lockout
- **INCREMENT_PIN_ATTEMPTS**: Increments failure counter
- **RESET_PIN_ATTEMPTS**: Clears counter on successful authentication

### PIN Attempt Flow
1. User enters PIN
2. Call VERIFY_PIN from Transaction Service
3. If PIN fails:
   - Call INCREMENT_PIN_ATTEMPTS
   - Check if attempts >= MAX_PIN_ATTEMPTS
   - If max reached: lock account and end session
   - If under max: prompt for PIN retry
4. If PIN succeeds:
   - Call RESET_PIN_ATTEMPTS
   - Advance to STATE_AUTHED

## Session Management Functions

### INIT_SESSION
- **Purpose**: Initialize/reset session to clean state
- **Behavior**:
  - Zero all session fields
  - Set state to STATE_IDLE
  - Reset PIN attempt counter
  - Clear TMF transaction tag
- **Usage**: Called at process start and after each session end

### SET_SESSION_ACCOUNT
- **Purpose**: Record authenticated account ID
- **Parameters**: 8-byte account ID from card reader
- **Behavior**:
  - Store account ID in session.acct_id
  - Advance state to STATE_CARD_READ
  - Reset PIN attempt counter

### ADVANCE_SESSION_STATE
- **Purpose**: Move session to next state
- **Parameters**: new_state (STATE_* literal)
- **Behavior**: Update session.session_state
- **Validation**: Caller responsible for valid state transitions

### SET_PENDING_AMOUNT
- **Purpose**: Store transaction amount for confirmation phase
- **Parameters**: amount (FIXED(2) in cents)
- **Behavior**: Store in session.pending_amount
- **Usage**: Bridge between amount entry and transaction execution

### SET_XFER_DESTINATION
- **Purpose**: Store transfer destination account ID
- **Parameters**: 8-byte destination account ID
- **Behavior**: Store in session.xfer_dest
- **Usage**: Required for transfer transactions

### END_SESSION
- **Purpose**: Clean session termination
- **Behavior**:
  1. Abort any open TMF transaction (safety net)
  2. Write SESSION_END audit record
  3. Call INIT_SESSION to reset state
- **Error Handling**: Returns STATUS_ERR_FILE_IO if audit write fails

## Session Security

### Timeout Management
- Sessions automatically timeout after inactivity period
- Timeout triggers END_SESSION and returns to STATE_IDLE
- All sensitive data cleared on timeout

### Transaction Safety
- Open TMF transactions automatically aborted on session end
- No partial transactions can survive session termination
- Audit trail maintains session lifecycle events

## Concurrency Considerations

### Single Session Per Terminal
- One session_rec per physical ATM terminal
- Terminal ID uniquely identifies session context
- No concurrent sessions on same terminal

### Process-Global State
- Session state held in server process data segment
- Not persisted to disk (in-memory only)
- Lost on process restart (acceptable for ATM sessions)

### Multi-Terminal Scaling
- Production deployment uses session array indexed by terminal_id
- Each terminal maintains independent session state
- No cross-terminal session interference

## Integration Points

### Transaction Service Integration
- Session Service calls Transaction Service for all business operations
- Passes session.acct_id for account operations
- Manages TMF transaction lifecycle around business calls

### Database Service Integration
- Session Service writes audit records for session lifecycle events
- Uses same TMF transaction context as business operations
- Ensures audit consistency with business data

### ATM Hardware Integration
- Session state drives ATM display and input prompts
- Hardware events trigger state transitions
- Terminal ID links session to physical device