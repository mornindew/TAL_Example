# System Constants Specification

## Overview
This document defines all system constants, status codes, transaction types, and business limits extracted from ATMDEF.TAL. These constants form the foundation for the microservices architecture and ensure consistency across service boundaries.

## Status Codes

### Success Codes
- **STATUS_SUCCESS** (0): Operation completed successfully

### Error Codes
- **STATUS_ERR_INVALID_AMT** (1): Amount is zero, negative, or malformed
- **STATUS_ERR_INSUFF_FUNDS** (2): Available balance less than requested amount
- **STATUS_ERR_LIMIT_EXCEED** (3): Amount exceeds per-transaction limit
- **STATUS_ERR_NO_DEST** (4): Transfer destination not specified
- **STATUS_ERR_NOT_FOUND** (5): Enscribe key lookup returned no record
- **STATUS_ERR_TXN_ABORT** (6): TMF transaction was aborted
- **STATUS_ERR_PIN_FAIL** (7): PIN verification failed
- **STATUS_ERR_ACCT_LOCKED** (8): Account locked due to maximum PIN attempts
- **STATUS_ERR_FILE_IO** (9): Enscribe file I/O error
- **STATUS_ERR_TMF** (10): TMF BEGINTRANSACTION/ENDTRANSACTION fault

### Status Code Usage
- All service operations return status codes for consistent error handling
- Success operations return STATUS_SUCCESS with additional data
- Error conditions return specific error codes with descriptive messages
- Client applications must handle all defined status codes

## Transaction Types

### Core Transaction Types
- **TXN_WITHDRAWAL** (1): Cash withdrawal from account
- **TXN_DEPOSIT** (2): Cash or check deposit to account
- **TXN_TRANSFER_DR** (3): Debit leg of inter-account transfer
- **TXN_TRANSFER_CR** (4): Credit leg of inter-account transfer
- **TXN_BALANCE_INQ** (5): Balance inquiry (read-only)

### Session Transaction Types
- **TXN_SESSION_START** (6): ATM session initiation
- **TXN_SESSION_END** (7): ATM session termination

### Transaction Type Usage
- Written to audit_rec.txn_type field for all transactions
- Used for transaction categorization and reporting
- Enables transaction-specific business rule enforcement
- Required for regulatory compliance and reconciliation

## Business Limits

### Transaction Amount Limits (in cents)
- **LIMIT_WITHDRAWAL_MAX** (100,000): Maximum withdrawal amount = $1,000.00
- **LIMIT_DEPOSIT_MAX** (5,000,000): Maximum deposit amount = $50,000.00
- **LIMIT_TRANSFER_MAX** (2,500,000): Maximum transfer amount = $25,000.00

### Security Limits
- **MAX_PIN_ATTEMPTS** (3): Maximum failed PIN attempts before account lockout

### Limit Enforcement
- All transaction services must validate amounts against applicable limits
- Limits enforced before TMF transaction begins to avoid unnecessary rollbacks
- Limits configurable per account type or customer segment in future versions
- Regulatory compliance requires audit trail of limit violations

## Session State Constants

### ATM Session States
- **STATE_IDLE** (0): Initial state, no card inserted
- **STATE_CARD_READ** (1): Card inserted and read, awaiting PIN
- **STATE_PIN_ENTRY** (2): PIN entry in progress
- **STATE_AUTHED** (3): PIN verified, user authenticated
- **STATE_TXN_SELECT** (4): Transaction type selection menu
- **STATE_TXN_AMOUNT** (5): Amount entry for transaction
- **STATE_TXN_CONFIRM** (6): Transaction confirmation screen
- **STATE_RECEIPT** (7): Receipt printing/display
- **STATE_SESSION_END** (8): Session termination

### State Transition Rules
- States must transition in logical order
- Invalid state transitions trigger session termination
- Timeout in any state returns to STATE_IDLE
- Security violations immediately advance to STATE_SESSION_END

## Account Status Constants

### Account Status Values
- **ACCT_STATUS_ACTIVE** (0): Account active and available for transactions
- **ACCT_STATUS_FROZEN** (1): Account frozen, no transactions allowed
- **ACCT_STATUS_LOCKED** (2): Account locked due to PIN failures
- **ACCT_STATUS_CLOSED** (3): Account closed, no access permitted

### Account Flags (Bit Field)
- **ACCT_FLAG_OVERDRAFT** (bit 0): Overdraft protection enabled
- **ACCT_FLAG_WIRE** (bit 1): Wire transfer capability enabled
- **ACCT_FLAG_INTL** (bit 2): International transaction capability enabled

## File System Constants

### Enscribe File Names
- **ACCT_FILE_NAME**: "$DATA1.ATMSYS.ACCOUNTS"
- **AUDIT_FILE_NAME**: "$DATA1.ATMSYS.AUDITLOG"
- **SESSION_FILE_NAME**: "$DATA1.ATMSYS.SESSIONS"

### Record and Key Lengths
- **ACCT_FILE_KEYLEN** (8): Account ID key length in bytes
- **ACCT_REC_LEN** (80): Account record length in bytes
- **AUDIT_FILE_KEYLEN** (12): Audit log key length (timestamp + sequence)
- **AUDIT_REC_LEN** (64): Audit record length in bytes
- **SESSION_REC_LEN** (48): Session record length in bytes

## System Identification

### Version Information
- **ATM_VERSION_MAJOR** (4): Major version number
- **ATM_VERSION_MINOR** (2): Minor version number
- **ATM_SYSTEM_NAME**: "NONST0P/ATM"

### Boolean Constants
- **TRUE** (1): Boolean true value (TAL has no native boolean type)
- **FALSE** (0): Boolean false value

## Event Management System (EMS) Constants

### Information Events
- **EMS_ATM_INFO** (1000): General ATM information events
- **EMS_ATM_WARN** (1001): ATM warning events
- **EMS_ATM_ERROR** (1002): ATM error events

### Transaction Events
- **EMS_TXN_COMMIT** (1010): Transaction commit events
- **EMS_TXN_ABORT** (1011): Transaction abort events

### Security Events
- **EMS_PIN_FAIL** (1020): PIN verification failure events
- **EMS_ACCT_LOCK** (1021): Account lockout events

### Session Events
- **EMS_SESSION_START** (1030): Session start events
- **EMS_SESSION_END** (1031): Session end events

## Data Type Specifications

### FIXED(2) Scaling
- All monetary amounts stored as FIXED(2) = scaled INT(4)
- Scale factor: 100 (multiply by 100 to convert dollars to cents)
- Example: $48.20 stored as 4820
- Range: -$21,474,836.47 to $21,474,836.47

### String Specifications
- Account IDs: 8-byte ASCII, right-padded with spaces
- PIN blocks: 8-byte ISO-0 format (HSM-encrypted in production)
- Account holder names: 30-byte ASCII, space-padded
- Account types: 10-byte ASCII ("CHECKING  ", "SAVINGS   ", "BUSINESS  ")

### Timestamp Format
- JULIANTIMESTAMP: Microseconds since January 1, 2000 (J2000)
- 64-bit signed integer (INT(4) in TAL)
- Used for audit trail and session timing

## Microservices Mapping

### Transaction Service Constants
- All STATUS_* codes for transaction operations
- All TXN_* types for transaction categorization
- All LIMIT_* values for business rule enforcement

### Session Service Constants
- All STATE_* values for session state management
- MAX_PIN_ATTEMPTS for security enforcement
- Session-related EMS event codes

### Database Service Constants
- All file names and record lengths
- Account status and flag constants
- Audit record structure constants

### Cross-Service Constants
- Status codes used by all services for consistent error handling
- Data type specifications for API contract compliance
- Event codes for distributed logging and monitoring

## Migration Considerations

### Backward Compatibility
- Maintain existing constant values during migration
- Add new constants with higher numeric values
- Deprecate unused constants gradually

### Cloud Native Adaptations
- Map Enscribe file names to cloud storage identifiers
- Adapt TMF concepts to distributed transaction patterns
- Preserve business rule constants across platforms

### Configuration Management
- Extract constants to configuration files in cloud deployment
- Enable environment-specific constant overrides
- Maintain constant versioning for rollback capability