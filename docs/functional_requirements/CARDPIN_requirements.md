# CARDPIN Functional Requirements

## Overview
CARDPIN.TAL handles card reader interface and PIN entry processing, including security controls and account lockout mechanisms.

## Business Logic

### Card Reader Interface
- Processes card insertion events from terminal controller
- Handles magnetic stripe, EMV chip, and contactless card types
- Extracts account information from card data
- Validates card format and expiry information

### PIN Entry Processing
- Interfaces with EPP (Encrypted PIN Pad) hardware
- Processes encrypted PIN blocks from secure hardware
- Handles PIN entry timeouts, cancellations, and tamper events
- Maintains PIN security throughout processing chain

### Account Validation
- Verifies account existence in database
- Checks account status (active, frozen, locked, closed)
- Validates card-to-account relationship
- Enforces account access controls

### Security Controls
- Implements PIN attempt limiting (MAX_PIN_ATTEMPTS = 3)
- Tracks failed PIN attempts per session
- Enforces progressive security responses
- Maintains audit trail of security events

### Account Lockout Logic
- Automatically locks accounts after maximum PIN failures
- Updates account status in database
- Generates security audit events
- Prevents further access to compromised accounts

## Procedures

### PROCESS_CARD_INSERT
**Purpose**: Handles card insertion and initial validation
**Business Logic**:
- Validates account exists in Enscribe database
- Checks account is not closed or hard-locked
- Stores account ID in session context
- Advances session state to PIN_ENTRY
- Logs session start event

**Card Validation Rules**:
- Account must exist in ACCOUNTS file
- Account status must not be CLOSED (3)
- Card data must be properly formatted
- Account must be accessible for transactions

**State Management**:
- Calls SET_SESSION_ACCOUNT with card account ID
- Advances session state to STATE_PIN_ENTRY
- Initializes session context for PIN processing

**Error Handling**:
- STATUS_ERR_NOT_FOUND for missing accounts
- STATUS_ERR_ACCT_LOCKED for closed accounts
- Comprehensive audit logging of card events

### PROCESS_PIN_ENTRY
**Purpose**: Processes PIN entry completion from EPP
**Business Logic**:
- Validates EPP hardware status (no errors/tamper)
- Calls VERIFY_PIN with encrypted PIN block
- Tracks PIN attempt failures per session
- Implements account lockout on maximum failures
- Advances to authenticated state on success

**PIN Verification Flow**:
1. Check EPP hardware status
2. Call VERIFY_PIN with encrypted PIN block
3. On success: reset attempts, advance to STATE_AUTHED
4. On failure: increment attempts, check lockout threshold
5. On max attempts: lock account, end session

**Security Controls**:
- Maximum 3 PIN attempts per session
- Account lockout on maximum failures
- Audit trail of all PIN events
- Secure PIN block handling

**EPP Integration**:
- Handles EPP status codes (OK, timeout, cancel, tamper)
- Processes encrypted PIN blocks securely
- No plaintext PIN exposure in application

### LOCK_ACCOUNT
**Purpose**: Locks account after maximum PIN failures
**Business Logic**:
- Sets account status to LOCKED (2) in database
- Updates PIN attempt counter to maximum
- Wrapped in dedicated TMF transaction
- Generates security audit events

**Database Update**:
- READ_ACCOUNT_FOR_UPDATE to lock record
- Set acct_status = 2 (LOCKED)
- Set pin_attempts = MAX_PIN_ATTEMPTS
- UPDATE_ACCOUNT_RECORD to persist changes

**Transaction Management**:
- Self-contained TMF transaction
- Automatic rollback on database errors
- Consistent error handling

**Security Audit**:
- Generates account lockout audit event
- Logs security violation for monitoring
- Enables fraud detection and response

### EJECT_CARD
**Purpose**: Commands terminal to eject card
**Business Logic**:
- Sends card eject command to terminal controller
- Called at end of every session (normal or abnormal)
- Ensures physical security of card
- Logs card ejection event

**Terminal Integration**:
- Uses PATHSEND to communicate with terminal controller
- Sends CMD_EJECT_CARD command
- Handles terminal communication errors

**Session Cleanup**:
- Called from session end processing
- Ensures card is returned to customer
- Completes physical session termination

## Card Data Processing

### Card Types Supported
- Magnetic stripe cards (card_type = 0)
- EMV chip cards (card_type = 1)
- Contactless cards (card_type = 2)

### Card Data Elements
- Primary account number (8 ASCII bytes)
- Cardholder name from track-1 data
- Card expiry month and year
- Service code from track-2 data

### Card Validation
- Account number format validation
- Expiry date checking
- Service code interpretation
- Card type compatibility

## PIN Processing Security

### Hardware Security Module Integration
- Production uses HSM for PIN verification
- Encrypted PIN blocks never decrypted in application
- PIN comparison performed in secure hardware boundary
- No plaintext PIN exposure

### PIN Block Format
- ISO-0 PIN block format
- 8-byte encrypted PIN block from EPP
- PIN length validation (4 digits)
- Secure PIN block transmission

### Security Controls
- PIN attempt limiting per session
- Progressive security responses
- Account lockout mechanisms
- Comprehensive audit trail

## Account Status Management

### Account Status Codes
- 0 = ACTIVE (all operations allowed)
- 1 = FROZEN (no debits allowed)
- 2 = LOCKED (no operations allowed)
- 3 = CLOSED (account terminated)

### Status Validation Rules
- ACTIVE accounts: full transaction access
- FROZEN accounts: deposits and inquiries only
- LOCKED accounts: no access (PIN failures)
- CLOSED accounts: no access (account terminated)

### Status Updates
- Automatic lockout on PIN failures
- Manual status changes via administrative interface
- Audit trail of all status changes
- Real-time status enforcement

## Error Handling

### EPP Hardware Errors
- Timeout: customer took too long
- Cancel: customer pressed cancel button
- Tamper: physical tampering detected
- All EPP errors result in session termination

### PIN Verification Errors
- Invalid PIN: increment attempt counter
- Account not found: terminate session
- Account locked: terminate session
- Database errors: terminate session

### Card Reader Errors
- Invalid card format: reject card
- Unreadable card: reject card
- Expired card: reject card
- Database errors: reject card

## Security Audit Events

### PIN Failure Events
- Account ID and attempt number
- Terminal ID and timestamp
- Severity: WARNING (monitored by fraud detection)
- Automatic escalation on patterns

### Account Lockout Events
- Account ID and lockout reason
- Terminal ID and timestamp
- Severity: ERROR (immediate attention)
- Security team notification

### Session Events
- Session start/end with account ID
- Terminal ID and duration
- Normal vs. abnormal termination
- Complete session audit trail

## Microservice Mapping
This module will become the **Card-PIN Service** responsible for:
- Card reader hardware integration
- PIN entry and verification processing
- Account security and lockout management
- Hardware security module integration