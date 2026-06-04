# ATMSVR Functional Requirements

## Overview
ATMSVR.TAL implements the main ATM server process that handles request/reply message processing through the NonStop PATHWAY framework.

## Business Logic

### Request/Reply Message Processing
- Receives fixed-format `atm_request_msg` structures via PATHSEND
- Returns `atm_reply_msg` structures via REPLYX
- Supports message types: card insert, PIN entry, withdraw, deposit, transfer, balance inquiry, session end

### PATHWAY Server Framework
- Utilizes NonStop PATHWAY ServerClass for:
  - Multiple concurrent terminal connections (one server instance per terminal)
  - Automatic restart of failed server processes (NonStop fault tolerance)
  - Load balancing across server instances
- Main server loop blocks on READUPDATEX waiting for requests

### Message Dispatch Logic
- Routes incoming requests based on `msg_type` field
- Validates session state before processing transactions
- Maintains terminal ID from request messages

### Session State Validation
- Guards transaction operations with session state checks
- Requires STATE_AUTHED for financial transactions
- Returns STATUS_ERR_TXN_ABORT for invalid state transitions

### Terminal Connection Management
- Captures terminal_id from every incoming request
- Maintains process-global terminal identifier
- Handles connection errors and server loop failures

## Procedures

### ATM_SERVER_MAIN
**Purpose**: PATHWAY server process entry point
**Business Logic**:
- Initializes subsystems (session, database, logger)
- Implements main PATHWAY receive loop
- Handles process restart and fault tolerance
- Manages graceful shutdown

### DISPATCH_REQUEST
**Purpose**: Routes incoming requests to appropriate handlers
**Business Logic**:
- Message type validation and routing
- Request/reply message correlation
- Error handling for unknown message types

### HANDLE_CARD_INSERT
**Purpose**: Processes card insertion events
**Business Logic**:
- Validates account existence in database
- Returns cardholder name and account type for display
- Initiates session state management

### HANDLE_PIN_ENTRY
**Purpose**: Processes PIN entry completion
**Business Logic**:
- Delegates to PIN verification subsystem
- Tracks PIN attempt failures
- Returns remaining PIN attempts to terminal

### HANDLE_WITHDRAW
**Purpose**: Processes withdrawal transactions
**Business Logic**:
- Validates authenticated session state
- Delegates to transaction processing subsystem
- Sets receipt ready flag on success
- Returns updated balance information

### HANDLE_DEPOSIT
**Purpose**: Processes deposit transactions
**Business Logic**:
- Validates authenticated session state
- Delegates to transaction processing subsystem
- Sets receipt ready flag on success
- Returns updated balance information

### HANDLE_TRANSFER
**Purpose**: Processes fund transfer transactions
**Business Logic**:
- Validates authenticated session state
- Delegates to transaction processing subsystem
- Handles source and destination account processing
- Sets receipt ready flag on success

### HANDLE_BALANCE_INQ
**Purpose**: Processes balance inquiry requests
**Business Logic**:
- Validates authenticated session state
- Retrieves current and available balances
- Sets receipt ready flag on success
- Read-only operation with no state changes

### HANDLE_SESSION_END
**Purpose**: Processes session termination
**Business Logic**:
- Terminates current session
- Triggers card ejection
- Sets card eject flag in reply
- Cleans up session resources

## Microservice Mapping
This module will become the **ATM Gateway Service** responsible for:
- Request routing and orchestration
- Session state coordination
- Terminal connection management
- Message format translation between legacy and modern APIs