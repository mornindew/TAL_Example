# SESSION Functional Requirements

## Overview
SESSION.TAL manages ATM session state and provides TMF transaction lifecycle wrappers for the NonStop Transaction Monitoring Facility.

## Business Logic

### Session State Machine
- Manages session lifecycle from card insert to session end
- Tracks current state: IDLE → CARD_READ → PIN_ENTRY → AUTHED → TXN_* → SESSION_END
- Validates state transitions for security and business rules
- Maintains session context across multiple request/reply cycles

### TMF Transaction Wrappers
- Provides simplified interface to NonStop TMF operations
- Manages transaction tags for transaction identification
- Handles transaction lifecycle: BEGIN → COMMIT/ABORT
- Integrates with Enscribe file operations for ACID properties

### PIN Attempt Tracking
- Counts failed PIN attempts per session
- Enforces MAX_PIN_ATTEMPTS business rule
- Resets counter on successful authentication
- Triggers account lockout on maximum failures

### Session Lifecycle Management
- Initializes session state at startup and after card eject
- Maintains session context during transaction processing
- Cleans up session resources on termination
- Provides session recovery and error handling

## Procedures

### INIT_SESSION
**Purpose**: Initializes session state to clean slate
**Business Logic**:
- Zeros all session record fields
- Sets session state to STATE_IDLE
- Resets PIN attempt counter
- Clears TMF transaction tag

**Usage Patterns**:
- Called at process startup
- Called after every card eject
- Called for session recovery after errors

### SET_SESSION_ACCOUNT
**Purpose**: Records authenticated account and advances state
**Business Logic**:
- Stores account ID from card reader
- Advances session state to STATE_CARD_READ
- Resets PIN attempt counter for new session
- Establishes session context for subsequent operations

**State Transition**: STATE_IDLE → STATE_CARD_READ

### ADVANCE_SESSION_STATE
**Purpose**: Moves session state machine to next state
**Business Logic**:
- Updates current session state
- Validates state transition rules
- Maintains session state consistency
- Enables state-based operation validation

**State Validation**: Ensures valid state transitions per ATM workflow

### BEGIN_TMF_TRANSACTION
**Purpose**: Wrapper around NonStop BEGINTRANSACTION
**Business Logic**:
- Opens new TMF transaction context
- Stores transaction tag in session record
- Provides error handling for TMF failures
- Enables ACID transaction processing

**Transaction Management**:
- Returns transaction tag for subsequent operations
- Handles TMF initialization errors
- Integrates with session state tracking

### COMMIT_TMF_TRANSACTION
**Purpose**: Wrapper around ENDTRANSACTION
**Business Logic**:
- Commits all Enscribe updates in transaction
- Clears stored TMF tag on success
- Provides error handling for commit failures
- Ensures transaction durability

**Commit Processing**:
- Makes all transaction updates durable
- Releases all locks acquired during transaction
- Handles commit failures appropriately

### ABORT_TMF_TRANSACTION
**Purpose**: Wrapper around ABORTTRANSACTION
**Business Logic**:
- Rolls back all Enscribe updates since BEGIN
- Always clears TMF tag regardless of outcome
- Releases all locks acquired during transaction
- Provides transaction recovery mechanism

**Rollback Processing**:
- Undoes all database changes in transaction
- Restores database to pre-transaction state
- Handles rollback for error recovery

### INCREMENT_PIN_ATTEMPTS
**Purpose**: Tracks failed PIN attempts for security
**Business Logic**:
- Increments session PIN failure counter
- Returns new count for limit checking
- Enables caller to enforce MAX_PIN_ATTEMPTS
- Supports account lockout logic

**Security Enforcement**:
- Tracks attempts per session
- Enables progressive security responses
- Supports fraud detection patterns

### RESET_PIN_ATTEMPTS
**Purpose**: Clears PIN failure counter after success
**Business Logic**:
- Resets PIN attempt counter to zero
- Called after successful PIN verification
- Enables fresh PIN attempts for new sessions
- Maintains security state consistency

### SET_PENDING_AMOUNT
**Purpose**: Stores transaction amount in session context
**Business Logic**:
- Captures entered transaction amount
- Makes amount available for confirmation and execution phases
- Supports multi-step transaction workflows
- Maintains transaction context across requests

**Transaction Context**: Bridges amount entry and transaction execution

### SET_XFER_DESTINATION
**Purpose**: Records transfer destination account in session
**Business Logic**:
- Stores destination account ID for transfers
- Maintains transfer context across transaction steps
- Supports multi-step transfer workflows
- Enables transfer validation and execution

### END_SESSION
**Purpose**: Terminates current ATM session cleanly
**Business Logic**:
- Aborts any uncommitted TMF transaction (safety net)
- Writes SESSION_END audit record
- Resets all session state to IDLE
- Provides clean session termination

**Session Cleanup**:
- Ensures no orphaned transactions
- Maintains audit trail completeness
- Prepares for next session

**Safety Mechanisms**:
- Automatic transaction abort prevents data corruption
- Comprehensive session state reset
- Audit trail for session lifecycle

## Session State Transitions

### Normal Flow
1. IDLE → CARD_READ (card inserted)
2. CARD_READ → PIN_ENTRY (account validated)
3. PIN_ENTRY → AUTHED (PIN verified)
4. AUTHED → TXN_* (transaction selected)
5. TXN_* → SESSION_END (transaction complete)
6. SESSION_END → IDLE (card ejected)

### Error Flows
- Any state → IDLE (card eject or error)
- PIN_ENTRY → IDLE (max PIN attempts)
- Any state → IDLE (session timeout)

## Security Controls

### PIN Attempt Limiting
- Maximum 3 PIN attempts per session
- Progressive delay between attempts
- Account lockout on maximum failures
- Audit trail of PIN failures

### Session Isolation
- Each session maintains independent state
- No cross-session data leakage
- Clean session initialization
- Secure session termination

### Transaction Integrity
- TMF ensures ACID properties
- Automatic rollback on failures
- Consistent error handling
- Complete audit trail

## Error Handling

### TMF Transaction Errors
- Graceful handling of BEGIN/COMMIT/ABORT failures
- Consistent error code mapping
- Session state recovery
- Audit trail of transaction failures

### Session State Errors
- Invalid state transition detection
- Automatic session recovery
- Error logging and alerting
- Graceful degradation

### Resource Cleanup
- Automatic transaction abort on session end
- Complete session state reset
- Resource leak prevention
- Clean error recovery

## Microservice Mapping
This module will become the **Session Service** responsible for:
- Session state management and persistence
- Authentication state tracking
- Transaction context management
- Session security and lifecycle control