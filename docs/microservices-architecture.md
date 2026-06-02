# Microservices Architecture for ATM Transaction Processing System

## Overview

This document defines the microservices architecture boundaries for modernizing the NonStop ATM Transaction Processing System from a monolithic TAL-based application to a cloud-native microservices architecture. The service boundaries are designed using Domain-Driven Design (DDD) principles, analyzing the existing TAL procedures to identify bounded contexts and business capabilities.

## Service Boundaries

The microservices architecture decomposes the monolithic ATM system into five core services, each representing a distinct bounded context within the ATM transaction processing domain:

### 1. Authentication Service
**Bounded Context**: Card Authentication and PIN Verification  
**TAL Source**: `CARDPIN.TAL`

**Responsibilities**:
- Card reader interface and magnetic stripe/EMV chip processing
- PIN entry handling and encrypted PIN block management
- PIN verification against stored credentials
- Account lockout management after failed PIN attempts
- Card ejection control
- Security event logging for authentication failures

**Core Entities**:
- Card Data (account ID, cardholder name, card type, expiry)
- PIN Entry (encrypted PIN block, attempt count)
- Authentication Session

**Key Operations**:
- `processCardInsert()` - validates card data and initiates authentication
- `processPinEntry()` - handles PIN verification with HSM integration
- `lockAccount()` - enforces security policies for failed attempts
- `ejectCard()` - terminates authentication session

### 2. Account Service
**Bounded Context**: Account Management and Balance Operations  
**TAL Source**: `DBACCESS.TAL` account operations

**Responsibilities**:
- Account record management and persistence
- Account status validation (active, frozen, locked, closed)
- Account holder information management
- Account type classification (checking, savings, business)
- Balance and available funds tracking
- Account security flags and overdraft settings

**Core Entities**:
- Account (ID, holder name, type, status, flags)
- Account Balance (current balance, available balance)
- Account Security (PIN block, attempt counters)

**Key Operations**:
- `getAccount()` - retrieve account information
- `updateAccountStatus()` - modify account state
- `getAccountBalance()` - read-only balance inquiry
- `validateAccountAccess()` - check account availability for transactions

### 3. Transaction Service
**Bounded Context**: Financial Transaction Processing  
**TAL Source**: `TRANSACT.TAL`

**Responsibilities**:
- Core banking transaction execution (debit, credit, transfer)
- Transaction amount validation and business rule enforcement
- Transaction limit checking (withdrawal, deposit, transfer limits)
- Atomic multi-account operations for transfers
- Transaction rollback and error handling
- Post-transaction balance calculation

**Core Entities**:
- Transaction (type, amount, source account, destination account)
- Transaction Limits (withdrawal max, deposit max, transfer max)
- Transaction Result (new balance, status)

**Key Operations**:
- `debitAccount()` - withdraw funds with validation
- `creditAccount()` - deposit funds with validation  
- `transferFunds()` - atomic inter-account transfer
- `validateTransactionLimits()` - enforce business rules

### 4. Session Service
**Bounded Context**: ATM Session Lifecycle Management  
**TAL Source**: `SESSION.TAL`

**Responsibilities**:
- ATM session state machine management
- Session initialization and termination
- TMF transaction lifecycle coordination
- Session timeout and cleanup
- Multi-terminal session tracking
- Session security and isolation

**Core Entities**:
- ATM Session (state, account ID, terminal ID, timestamps)
- Session State (idle, card read, PIN entry, authenticated, transaction)
- TMF Transaction Context (transaction tag, status)

**Key Operations**:
- `initSession()` - create new ATM session
- `advanceSessionState()` - manage state transitions
- `beginTransaction()` - start ACID transaction context
- `commitTransaction()` - finalize transaction
- `abortTransaction()` - rollback on failure
- `endSession()` - cleanup and audit session termination

### 5. Audit Service
**Bounded Context**: Audit Logging and Event Management  
**TAL Source**: `LOGGER.TAL`

**Responsibilities**:
- Transaction audit trail persistence
- EMS (Event Management System) integration
- Security event logging and monitoring
- Compliance audit record generation
- Log message formatting and structured logging
- Event correlation and sequence management

**Core Entities**:
- Audit Record (timestamp, transaction type, accounts, amount, status)
- Log Entry (event number, severity, message, timestamp)
- Security Event (PIN failures, account lockouts, session events)

**Key Operations**:
- `writeAuditRecord()` - persist transaction audit trail
- `logTransactionCommit()` - record successful transactions
- `logTransactionAbort()` - record failed transactions
- `logSecurityEvent()` - track authentication and security events
- `logSessionEvent()` - audit session lifecycle events

## API Contracts for Inter-Service Communication

### Authentication Service APIs

#### POST /auth/card-insert
```json
{
  "accountId": "ACC-1004",
  "cardholderName": "John K. Martinez",
  "cardType": "magnetic|chip|contactless",
  "expiryMonth": 12,
  "expiryYear": 2027,
  "terminalId": "ATM001"
}
```

#### POST /auth/pin-verify
```json
{
  "accountId": "ACC-1004",
  "encryptedPinBlock": "base64-encoded-pin-block",
  "terminalId": "ATM001"
}
```

### Account Service APIs

#### GET /accounts/{accountId}
```json
{
  "accountId": "ACC-1004",
  "holderName": "John K. Martinez",
  "accountType": "CHECKING",
  "status": "ACTIVE",
  "balance": 4820.00,
  "availableBalance": 4820.00
}
```

#### GET /accounts/{accountId}/balance
```json
{
  "accountId": "ACC-1004",
  "balance": 4820.00,
  "availableBalance": 4820.00
}
```

### Transaction Service APIs

#### POST /transactions/withdraw
```json
{
  "accountId": "ACC-1004",
  "amount": 200.00,
  "terminalId": "ATM001"
}
```

#### POST /transactions/deposit
```json
{
  "accountId": "ACC-1004",
  "amount": 500.00,
  "terminalId": "ATM001"
}
```

#### POST /transactions/transfer
```json
{
  "sourceAccountId": "ACC-1004",
  "destinationAccountId": "ACC-2081",
  "amount": 300.00,
  "terminalId": "ATM001"
}
```

### Session Service APIs

#### POST /sessions
```json
{
  "terminalId": "ATM001",
  "accountId": "ACC-1004"
}
```

#### PUT /sessions/{sessionId}/state
```json
{
  "sessionId": "sess-12345",
  "newState": "AUTHENTICATED",
  "terminalId": "ATM001"
}
```

#### DELETE /sessions/{sessionId}
```json
{
  "sessionId": "sess-12345",
  "terminalId": "ATM001"
}
```

### Audit Service APIs

#### POST /audit/transaction
```json
{
  "transactionType": "WITHDRAWAL",
  "sourceAccountId": "ACC-1004",
  "amount": 200.00,
  "balanceAfter": 4620.00,
  "status": "SUCCESS",
  "terminalId": "ATM001",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### POST /audit/security-event
```json
{
  "eventType": "PIN_FAILURE",
  "accountId": "ACC-1004",
  "attemptNumber": 2,
  "terminalId": "ATM001",
  "timestamp": "2024-01-15T10:25:00Z"
}
```

## Service Communication Patterns

### Synchronous Communication
- **Authentication → Account**: Verify account exists and is accessible
- **Transaction → Account**: Read/update account balances
- **Session → Authentication**: Coordinate authentication state
- **All Services → Audit**: Record events and transactions

### Asynchronous Communication
- **Audit Service**: Receives events via message queue for non-blocking audit logging
- **Security Events**: Published to event stream for real-time fraud monitoring

### Transaction Coordination
- **Saga Pattern**: For complex multi-service transactions (transfers involving multiple accounts)
- **Two-Phase Commit**: For critical ACID operations requiring strong consistency
- **Compensating Actions**: For rollback scenarios in distributed transactions

## Data Consistency and ACID Properties

### Strong Consistency Requirements
- **Account Balance Updates**: Must maintain ACID properties
- **Transaction Processing**: Atomic operations across account modifications
- **Authentication State**: Consistent PIN attempt tracking

### Eventual Consistency Acceptable
- **Audit Logging**: Can be eventually consistent for performance
- **Session Cleanup**: Background cleanup processes
- **Monitoring Events**: Real-time monitoring can tolerate slight delays

## Security Considerations

### Service-to-Service Authentication
- **mTLS**: Mutual TLS for all inter-service communication
- **JWT Tokens**: Service identity and authorization
- **API Gateway**: Centralized authentication and rate limiting

### Data Protection
- **PIN Security**: HSM integration maintained in Authentication Service
- **PCI Compliance**: Sensitive data isolation and encryption
- **Audit Trail**: Immutable audit logs with digital signatures

## Deployment and Infrastructure

### Container Strategy
- Each service deployed as independent Docker containers
- Kubernetes orchestration for scaling and resilience
- Service mesh (Istio) for traffic management and security

### Data Storage
- **Account Service**: PostgreSQL with read replicas
- **Transaction Service**: PostgreSQL with ACID guarantees
- **Session Service**: Redis for fast session state management
- **Audit Service**: Time-series database (InfluxDB) for audit logs
- **Authentication Service**: HSM integration for PIN verification

### Monitoring and Observability
- **Distributed Tracing**: Jaeger for transaction flow tracking
- **Metrics**: Prometheus for service health and performance
- **Logging**: Centralized logging with ELK stack
- **Alerting**: Real-time alerts for security and operational events

## Migration Strategy

### Phase 1: Extract Audit Service
- Implement audit service with existing LOGGER.TAL functionality
- Dual-write pattern during transition

### Phase 2: Extract Authentication Service  
- Migrate CARDPIN.TAL procedures to Authentication Service
- Maintain HSM integration for PIN verification

### Phase 3: Extract Session Service
- Implement session management with SESSION.TAL logic
- Coordinate with Authentication Service for state management

### Phase 4: Extract Account Service
- Migrate account operations from DBACCESS.TAL
- Implement account balance management APIs

### Phase 5: Extract Transaction Service
- Migrate TRANSACT.TAL procedures to Transaction Service
- Implement distributed transaction coordination

### Phase 6: Decommission Monolith
- Complete migration of ATMSVR.TAL dispatcher logic
- Remove legacy TAL system dependencies

This microservices architecture maintains the robust ACID properties and fault tolerance of the original NonStop system while enabling cloud-native scalability, maintainability, and modern development practices.