# Event-Driven Communication Patterns

This document defines the event-driven communication patterns used in the ATM microservices architecture for asynchronous cross-service interactions.

## Overview

The ATM system uses Apache Kafka as the primary message broker for event-driven communication. Events are used for:

- Audit logging and compliance tracking
- Real-time monitoring and alerting
- Data synchronization between services
- Decoupled service communication
- Event sourcing for critical operations

## Event Categories

### 1. Domain Events
Events that represent business-significant occurrences in the ATM system.

### 2. Integration Events
Events used for communication between bounded contexts (microservices).

### 3. System Events
Events related to system operations, health, and monitoring.

## Event Schema Standards

All events follow a common schema structure:

```json
{
  "eventId": "uuid",
  "eventType": "string",
  "eventVersion": "string",
  "source": "string",
  "timestamp": "ISO8601",
  "correlationId": "uuid",
  "causationId": "uuid",
  "data": {},
  "metadata": {}
}
```

## Event Types and Patterns

### Account Service Events

#### AccountCreated
**Topic:** `atm.accounts.created`  
**Producer:** Account Service  
**Consumers:** Audit Service, Analytics Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "eventType": "AccountCreated",
  "eventVersion": "1.0",
  "source": "account-service",
  "timestamp": "2024-01-15T10:30:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440001",
  "data": {
    "accountId": "ACC-1004",
    "holderName": "John K. Martinez",
    "accountType": "CHECKING",
    "initialBalance": 0.00,
    "status": "ACTIVE",
    "createdAt": "2024-01-15T10:30:00Z"
  },
  "metadata": {
    "terminalId": "ATM-001",
    "branchCode": "BR001"
  }
}
```

#### AccountBalanceUpdated
**Topic:** `atm.accounts.balance-updated`  
**Producer:** Account Service  
**Consumers:** Transaction Service, Audit Service, Notification Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440002",
  "eventType": "AccountBalanceUpdated",
  "eventVersion": "1.0",
  "source": "account-service",
  "timestamp": "2024-01-15T10:35:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440003",
  "causationId": "550e8400-e29b-41d4-a716-446655440004",
  "data": {
    "accountId": "ACC-1004",
    "previousBalance": 4820.00,
    "newBalance": 4720.00,
    "previousAvailableBalance": 4820.00,
    "newAvailableBalance": 4720.00,
    "changeAmount": -100.00,
    "changeReason": "WITHDRAWAL",
    "transactionId": "550e8400-e29b-41d4-a716-446655440004"
  },
  "metadata": {
    "terminalId": "ATM-001",
    "sessionId": "550e8400-e29b-41d4-a716-446655440005"
  }
}
```

#### AccountLocked
**Topic:** `atm.accounts.locked`  
**Producer:** Account Service  
**Consumers:** Session Service, Audit Service, Security Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440006",
  "eventType": "AccountLocked",
  "eventVersion": "1.0",
  "source": "account-service",
  "timestamp": "2024-01-15T10:40:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440007",
  "data": {
    "accountId": "ACC-1004",
    "lockReason": "PIN_FAILURES",
    "lockType": "SECURITY_LOCK",
    "lockedAt": "2024-01-15T10:40:00Z",
    "pinAttempts": 3,
    "previousStatus": "ACTIVE",
    "newStatus": "LOCKED"
  },
  "metadata": {
    "terminalId": "ATM-001",
    "sessionId": "550e8400-e29b-41d4-a716-446655440008"
  }
}
```

#### PinVerificationFailed
**Topic:** `atm.accounts.pin-verification-failed`  
**Producer:** Account Service  
**Consumers:** Session Service, Audit Service, Security Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440009",
  "eventType": "PinVerificationFailed",
  "eventVersion": "1.0",
  "source": "account-service",
  "timestamp": "2024-01-15T10:38:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440010",
  "data": {
    "accountId": "ACC-1004",
    "attemptNumber": 2,
    "remainingAttempts": 1,
    "verificationMethod": "PIN_BLOCK",
    "failureReason": "INVALID_PIN"
  },
  "metadata": {
    "terminalId": "ATM-001",
    "sessionId": "550e8400-e29b-41d4-a716-446655440011",
    "ipAddress": "192.168.1.100"
  }
}
```

### Transaction Service Events

#### TransactionStarted
**Topic:** `atm.transactions.started`  
**Producer:** Transaction Service  
**Consumers:** Account Service, Audit Service, Monitoring Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440012",
  "eventType": "TransactionStarted",
  "eventVersion": "1.0",
  "source": "transaction-service",
  "timestamp": "2024-01-15T10:35:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440013",
  "data": {
    "transactionId": "550e8400-e29b-41d4-a716-446655440014",
    "transactionType": "WITHDRAWAL",
    "sourceAccountId": "ACC-1004",
    "amount": 100.00,
    "status": "PENDING",
    "terminalId": "ATM-001",
    "sessionId": "550e8400-e29b-41d4-a716-446655440015"
  },
  "metadata": {
    "requestId": "550e8400-e29b-41d4-a716-446655440016"
  }
}
```

#### TransactionCompleted
**Topic:** `atm.transactions.completed`  
**Producer:** Transaction Service  
**Consumers:** Account Service, Audit Service, Notification Service, Analytics Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440017",
  "eventType": "TransactionCompleted",
  "eventVersion": "1.0",
  "source": "transaction-service",
  "timestamp": "2024-01-15T10:35:30Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440013",
  "causationId": "550e8400-e29b-41d4-a716-446655440012",
  "data": {
    "transactionId": "550e8400-e29b-41d4-a716-446655440014",
    "transactionType": "WITHDRAWAL",
    "sourceAccountId": "ACC-1004",
    "amount": 100.00,
    "balanceAfter": 4720.00,
    "status": "SUCCESS",
    "terminalId": "ATM-001",
    "sessionId": "550e8400-e29b-41d4-a716-446655440015",
    "receiptNumber": "RCP-20240115-001",
    "completedAt": "2024-01-15T10:35:30Z",
    "processingTimeMs": 500
  },
  "metadata": {
    "nodeId": "node-1",
    "processId": "txn-proc-001"
  }
}
```

#### TransactionFailed
**Topic:** `atm.transactions.failed`  
**Producer:** Transaction Service  
**Consumers:** Account Service, Audit Service, Monitoring Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440018",
  "eventType": "TransactionFailed",
  "eventVersion": "1.0",
  "source": "transaction-service",
  "timestamp": "2024-01-15T10:36:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440019",
  "data": {
    "transactionId": "550e8400-e29b-41d4-a716-446655440020",
    "transactionType": "WITHDRAWAL",
    "sourceAccountId": "ACC-1004",
    "amount": 5000.00,
    "status": "FAILED",
    "errorCode": "INSUFFICIENT_FUNDS",
    "errorMessage": "Available balance insufficient for withdrawal",
    "terminalId": "ATM-001",
    "sessionId": "550e8400-e29b-41d4-a716-446655440021",
    "failedAt": "2024-01-15T10:36:00Z"
  },
  "metadata": {
    "attemptNumber": 1,
    "retryable": false
  }
}
```

#### TransferInitiated
**Topic:** `atm.transactions.transfer-initiated`  
**Producer:** Transaction Service  
**Consumers:** Account Service, Audit Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440022",
  "eventType": "TransferInitiated",
  "eventVersion": "1.0",
  "source": "transaction-service",
  "timestamp": "2024-01-15T10:37:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440023",
  "data": {
    "transferId": "550e8400-e29b-41d4-a716-446655440024",
    "sourceAccountId": "ACC-1004",
    "destinationAccountId": "ACC-2081",
    "amount": 500.00,
    "description": "ATM Transfer",
    "status": "PENDING",
    "terminalId": "ATM-001",
    "sessionId": "550e8400-e29b-41d4-a716-446655440025"
  }
}
```

### Session Service Events

#### SessionStarted
**Topic:** `atm.sessions.started`  
**Producer:** Session Service  
**Consumers:** Audit Service, Monitoring Service, Analytics Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440026",
  "eventType": "SessionStarted",
  "eventVersion": "1.0",
  "source": "session-service",
  "timestamp": "2024-01-15T10:30:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440027",
  "data": {
    "sessionId": "550e8400-e29b-41d4-a716-446655440028",
    "accountId": "ACC-1004",
    "terminalId": "ATM-001",
    "cardType": "EMV_CHIP",
    "initialState": "CARD_READ",
    "expiresAt": "2024-01-15T10:45:00Z"
  },
  "metadata": {
    "cardExpiryMonth": 12,
    "cardExpiryYear": 2026
  }
}
```

#### SessionAuthenticated
**Topic:** `atm.sessions.authenticated`  
**Producer:** Session Service  
**Consumers:** Transaction Service, Audit Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440029",
  "eventType": "SessionAuthenticated",
  "eventVersion": "1.0",
  "source": "session-service",
  "timestamp": "2024-01-15T10:32:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440027",
  "causationId": "550e8400-e29b-41d4-a716-446655440026",
  "data": {
    "sessionId": "550e8400-e29b-41d4-a716-446655440028",
    "accountId": "ACC-1004",
    "terminalId": "ATM-001",
    "authenticationMethod": "PIN",
    "previousState": "PIN_ENTRY",
    "newState": "AUTHENTICATED",
    "pinAttempts": 1
  }
}
```

#### SessionExpired
**Topic:** `atm.sessions.expired`  
**Producer:** Session Service  
**Consumers:** Audit Service, Monitoring Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440030",
  "eventType": "SessionExpired",
  "eventVersion": "1.0",
  "source": "session-service",
  "timestamp": "2024-01-15T10:45:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440027",
  "data": {
    "sessionId": "550e8400-e29b-41d4-a716-446655440028",
    "accountId": "ACC-1004",
    "terminalId": "ATM-001",
    "duration": 900,
    "finalState": "TRANSACTION_SELECT",
    "reason": "TIMEOUT",
    "transactionsCompleted": 0
  }
}
```

#### SessionEnded
**Topic:** `atm.sessions.ended`  
**Producer:** Session Service  
**Consumers:** Audit Service, Analytics Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440031",
  "eventType": "SessionEnded",
  "eventVersion": "1.0",
  "source": "session-service",
  "timestamp": "2024-01-15T10:40:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440027",
  "data": {
    "sessionId": "550e8400-e29b-41d4-a716-446655440028",
    "accountId": "ACC-1004",
    "terminalId": "ATM-001",
    "duration": 600,
    "endReason": "USER_INITIATED",
    "transactionsCompleted": 2,
    "finalState": "SESSION_END"
  },
  "metadata": {
    "cardEjected": true,
    "receiptPrinted": true
  }
}
```

### Audit Service Events

#### AuditEventRecorded
**Topic:** `atm.audit.event-recorded`  
**Producer:** Audit Service  
**Consumers:** Compliance Service, Monitoring Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440032",
  "eventType": "AuditEventRecorded",
  "eventVersion": "1.0",
  "source": "audit-service",
  "timestamp": "2024-01-15T10:35:31Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440033",
  "data": {
    "auditEventId": "550e8400-e29b-41d4-a716-446655440034",
    "originalEventType": "TransactionCompleted",
    "originalEventId": "550e8400-e29b-41d4-a716-446655440017",
    "severity": "INFO",
    "category": "TRANSACTION",
    "accountId": "ACC-1004",
    "transactionId": "550e8400-e29b-41d4-a716-446655440014",
    "complianceFlags": ["PCI_DSS", "SOX"]
  }
}
```

#### SecurityEventDetected
**Topic:** `atm.audit.security-event-detected`  
**Producer:** Audit Service  
**Consumers:** Security Service, Monitoring Service, Notification Service

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440035",
  "eventType": "SecurityEventDetected",
  "eventVersion": "1.0",
  "source": "audit-service",
  "timestamp": "2024-01-15T10:40:00Z",
  "correlationId": "550e8400-e29b-41d4-a716-446655440036",
  "data": {
    "securityEventId": "550e8400-e29b-41d4-a716-446655440037",
    "eventType": "ACCOUNT_LOCKED",
    "severity": "HIGH",
    "accountId": "ACC-1004",
    "terminalId": "ATM-001",
    "description": "Account locked due to multiple PIN failures",
    "riskScore": 85,
    "requiresInvestigation": true
  },
  "metadata": {
    "detectionRules": ["PIN_FAILURE_THRESHOLD", "RAPID_ATTEMPTS"],
    "alertLevel": "IMMEDIATE"
  }
}
```

## Event Processing Patterns

### 1. Event Sourcing Pattern

Critical business events are stored as an immutable sequence of events, allowing for:
- Complete audit trail reconstruction
- Point-in-time state recovery
- Temporal queries and analysis

**Implementation:**
- Transaction events are stored in event store
- Account balance is derived from transaction events
- Session state can be reconstructed from session events

### 2. CQRS (Command Query Responsibility Segregation)

Separate read and write models for optimal performance:
- Commands modify state and generate events
- Queries read from optimized read models
- Read models are updated asynchronously from events

### 3. Saga Pattern

For distributed transactions across multiple services:
- Transfer transactions use choreography-based saga
- Each service publishes events and reacts to others
- Compensation events handle rollback scenarios

**Transfer Saga Example:**
1. `TransferInitiated` → Account Service validates source account
2. `SourceAccountDebited` → Account Service validates destination account  
3. `DestinationAccountCredited` → Transaction Service completes transfer
4. `TransferCompleted` → All services update their state

### 4. Event Replay Pattern

For system recovery and testing:
- Events can be replayed to rebuild system state
- Useful for disaster recovery scenarios
- Enables testing with production event streams

## Event Delivery Guarantees

### At-Least-Once Delivery
- All events are delivered at least once
- Consumers must be idempotent
- Duplicate detection using event IDs

### Ordering Guarantees
- Events within a partition are ordered
- Account-related events use account ID as partition key
- Session-related events use session ID as partition key

### Retry and Dead Letter Handling
- Failed event processing triggers exponential backoff retry
- After max retries, events go to dead letter queue
- Dead letter events trigger alerts for manual investigation

## Event Schema Evolution

### Versioning Strategy
- Events include version field for backward compatibility
- New event versions can add optional fields
- Breaking changes require new event types

### Schema Registry
- Confluent Schema Registry manages event schemas
- Avro schemas ensure type safety and evolution
- Backward and forward compatibility enforced

## Monitoring and Observability

### Event Metrics
- Event production rate per service
- Event consumption lag per consumer
- Failed event processing rate
- Dead letter queue depth

### Distributed Tracing
- Events include correlation and causation IDs
- Jaeger traces span across service boundaries
- End-to-end transaction visibility

### Event Dashboards
- Real-time event flow visualization
- Business metrics derived from events
- Anomaly detection on event patterns

## Security Considerations

### Event Encryption
- Sensitive data in events is encrypted at rest
- Field-level encryption for PII data
- Key rotation managed by cloud KMS

### Access Control
- Topic-level access control in Kafka
- Service accounts with minimal permissions
- Audit logging of event access

### Data Privacy
- PII data minimization in events
- GDPR compliance for data retention
- Right to be forgotten implementation

## Configuration

### Kafka Topics Configuration

```yaml
topics:
  atm.accounts.created:
    partitions: 3
    replication-factor: 3
    retention.ms: 2592000000  # 30 days
    
  atm.accounts.balance-updated:
    partitions: 6
    replication-factor: 3
    retention.ms: 7776000000  # 90 days
    
  atm.transactions.completed:
    partitions: 12
    replication-factor: 3
    retention.ms: 31536000000  # 1 year
    
  atm.sessions.started:
    partitions: 3
    replication-factor: 3
    retention.ms: 2592000000  # 30 days
    
  atm.audit.security-event-detected:
    partitions: 6
    replication-factor: 3
    retention.ms: 157680000000  # 5 years
```

### Consumer Groups

```yaml
consumer-groups:
  audit-service-group:
    topics: ["atm.accounts.*", "atm.transactions.*", "atm.sessions.*"]
    auto.offset.reset: earliest
    
  analytics-service-group:
    topics: ["atm.transactions.completed", "atm.sessions.ended"]
    auto.offset.reset: latest
    
  notification-service-group:
    topics: ["atm.accounts.locked", "atm.audit.security-event-detected"]
    auto.offset.reset: earliest
```