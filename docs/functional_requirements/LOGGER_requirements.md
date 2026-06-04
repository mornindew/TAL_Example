# LOGGER Functional Requirements

## Overview
LOGGER.TAL provides EMS (Event Management System) logging and Enscribe audit trail management for comprehensive system monitoring and regulatory compliance.

## Business Logic

### EMS Event Management
- Integrates with NonStop EMS for system-wide event logging
- Provides structured event logging with severity levels
- Enables real-time monitoring and alerting
- Supports operational management and troubleshooting

### Audit Trail Logging
- Maintains immutable audit trail in Enscribe files
- Links audit records to business transactions
- Ensures regulatory compliance and forensic capability
- Provides complete transaction history

### Security Event Tracking
- Logs security-relevant events (PIN failures, lockouts)
- Enables fraud detection and security monitoring
- Provides audit trail for security investigations
- Supports compliance with security regulations

### Transaction Logging
- Logs all transaction commits and aborts
- Correlates business events with technical events
- Provides operational visibility into transaction processing
- Enables performance monitoring and troubleshooting

## Procedures

### INIT_LOGGER
**Purpose**: Initializes EMS connection for logging
**Business Logic**:
- Opens connection to EMS Collector process ($0)
- Obtains EMS token for subsequent event writes
- Must be called once at process startup
- Non-fatal if EMS unavailable (degraded logging)

**EMS Integration**:
- Connects to system-wide event management
- Enables centralized log collection
- Supports distributed system monitoring

### WRITE_EMS_EVENT
**Purpose**: Low-level EMS event writer
**Business Logic**:
- Formats and sends structured event records
- Includes event number, severity, and message text
- Adds timestamp and system identification
- Handles EMS communication errors gracefully

**Event Structure**:
- Event number for categorization
- Severity level for filtering and alerting
- Julian timestamp for precise timing
- 80-character message text for details

**Error Handling**:
- Silent failure for logging errors
- No transaction abort for log failures
- Maintains system availability over logging

### LOG_INFO
**Purpose**: Convenience wrapper for informational events
**Business Logic**:
- Logs informational messages at INFO severity
- Used for normal operational events
- Provides operational visibility
- Supports system monitoring and troubleshooting

### LOG_WARN
**Purpose**: Convenience wrapper for warning events
**Business Logic**:
- Logs warning messages at WARN severity
- Used for unusual but non-critical conditions
- Triggers monitoring alerts
- Enables proactive problem resolution

### LOG_ERROR
**Purpose**: Convenience wrapper for error events
**Business Logic**:
- Logs error messages at ERROR severity
- Used for system errors and failures
- Triggers immediate alerts
- Enables rapid problem response

### LOG_TXN_COMMIT
**Purpose**: Logs successful transaction completion
**Business Logic**:
- Writes structured commit event to EMS
- Calls WRITE_AUDIT_RECORD for persistent audit trail
- Includes transaction type, account, amount, and balance
- Provides complete transaction visibility

**Dual Logging**:
- EMS event for real-time monitoring
- Enscribe audit record for persistent trail
- Ensures comprehensive transaction logging

**Audit Integration**:
- Builds audit record with BUILD_AUDIT_REC
- Writes to persistent audit file
- Links EMS events to audit records

### LOG_TXN_ABORT
**Purpose**: Records transaction abort events
**Business Logic**:
- Logs transaction failures with reason codes
- Includes account ID and failure reason
- Enables failure analysis and troubleshooting
- Supports system reliability monitoring

**Failure Analysis**:
- Captures specific failure reasons
- Links to account and transaction context
- Enables pattern analysis for improvements

### LOG_PIN_FAILURE
**Purpose**: Logs security audit events for PIN failures
**Business Logic**:
- Writes security audit event for failed PIN attempts
- Includes account ID and attempt number
- Logged at WARN severity for fraud monitoring
- Generates both EMS event and audit record

**Security Monitoring**:
- Enables fraud detection systems
- Supports security pattern analysis
- Provides evidence for investigations

**Dual Audit Trail**:
- EMS event for real-time alerting
- Audit record for persistent evidence
- Complete security event documentation

### LOG_ACCOUNT_LOCKED
**Purpose**: Records account lockout events
**Business Logic**:
- Logs account lockout at ERROR severity
- Generates both EMS event and audit record
- Triggers immediate security alerts
- Provides evidence for security investigations

**Security Response**:
- Immediate notification of security events
- Enables rapid response to threats
- Supports incident investigation

### LOG_SESSION_START / LOG_SESSION_END
**Purpose**: Logs session lifecycle events
**Business Logic**:
- Records session start and end events
- Includes account ID and terminal ID
- Provides session duration tracking
- Enables usage pattern analysis

**Session Tracking**:
- Complete session lifecycle visibility
- Usage pattern analysis
- Performance monitoring capability

### FORMAT_MSG
**Purpose**: Internal helper for message formatting
**Business Logic**:
- Assembles fixed-format 80-character log messages
- Combines literal strings with numeric/string values
- Handles TAL string formatting limitations
- Provides consistent message format

**Message Structure**:
- Fixed 80-character format
- Consistent field positioning
- Readable message format
- Structured data extraction capability

## Event Categories

### EMS Event Numbers
- EMS_ATM_INFO (1000): General informational events
- EMS_ATM_WARN (1001): Warning conditions
- EMS_ATM_ERROR (1002): Error conditions
- EMS_TXN_COMMIT (1010): Transaction commits
- EMS_TXN_ABORT (1011): Transaction aborts
- EMS_PIN_FAIL (1020): PIN verification failures
- EMS_ACCT_LOCK (1021): Account lockout events
- EMS_SESSION_START (1030): Session start events
- EMS_SESSION_END (1031): Session end events

### Severity Levels
- INFO (0): Normal operational events
- WARN (4): Unusual conditions requiring attention
- ERROR (8): Error conditions requiring immediate action

## Audit Trail Management

### Audit Record Structure
- Julian timestamp for precise timing
- Transaction type and amount
- Account IDs (source and destination)
- Balance after transaction
- Transaction status and result
- Terminal and node identification

### Audit Trail Integrity
- Immutable audit records (append-only)
- Time-based sequential keys
- Complete transaction history
- Tamper-evident audit trail

### Regulatory Compliance
- Complete financial transaction audit
- Security event documentation
- Retention policy compliance
- Audit trail accessibility

## Error Handling

### EMS Communication Errors
- Silent failure for EMS unavailability
- No impact on transaction processing
- Degraded logging capability
- Automatic retry on recovery

### Audit File Errors
- Transaction abort for audit failures
- Ensures audit trail completeness
- Maintains data integrity
- Consistent error handling

### Message Formatting Errors
- Graceful handling of format errors
- Default message on formatting failure
- Maintains logging capability
- Prevents logging system failure

## Performance Considerations

### Asynchronous Logging
- Non-blocking EMS event writes
- Minimal impact on transaction performance
- Buffered event delivery
- Scalable logging architecture

### Audit File Performance
- Sequential writes for optimal performance
- Time-based keys for efficient access
- Minimal overhead for audit generation
- Scalable audit trail management

## Monitoring and Alerting

### Real-time Monitoring
- EMS events for immediate visibility
- Severity-based alert routing
- Pattern detection capability
- Operational dashboard integration

### Security Monitoring
- PIN failure pattern detection
- Account lockout alerting
- Fraud detection integration
- Security incident response

### Performance Monitoring
- Transaction rate monitoring
- Error rate tracking
- System health indicators
- Capacity planning data

## Microservice Mapping
This module will become the **Audit Service** responsible for:
- Centralized logging and audit trail management
- Security event monitoring and alerting
- Regulatory compliance and audit support
- System monitoring and operational visibility