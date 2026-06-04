# ATM Microservices Architecture Design

## Executive Summary

This document defines the decomposition of the monolithic TAL ATM application into cloud-native microservices, establishing service boundaries, API contracts, and technology stack recommendations.

## Service Boundaries

### 1. Authentication Service
**Responsibility**: Card validation, PIN verification, session management
- **TAL Modules**: CARDPIN.TAL, SESSION.TAL (auth portions)
- **Data Ownership**: User sessions, authentication tokens, PIN verification
- **Key Operations**: 
  - Card insert validation
  - PIN verification with HSM integration
  - Session lifecycle management
  - Account lockout management

### 2. Account Service  
**Responsibility**: Account data management and balance inquiries
- **TAL Modules**: DBACCESS.TAL (account operations), portions of TRANSACT.TAL
- **Data Ownership**: Account records, customer information, account status
- **Key Operations**:
  - Account lookup and validation
  - Balance inquiries
  - Account status management
  - Customer information retrieval

### 3. Transaction Service
**Responsibility**: Financial transaction processing
- **TAL Modules**: TRANSACT.TAL (core transaction logic)
- **Data Ownership**: Transaction processing, business rules enforcement
- **Key Operations**:
  - Withdrawal processing
  - Deposit processing  
  - Fund transfers
  - Transaction validation and limits

### 4. Audit Service
**Responsibility**: Transaction logging, compliance, and monitoring
- **TAL Modules**: LOGGER.TAL, DBACCESS.TAL (audit operations)
- **Data Ownership**: Audit trails, transaction logs, compliance records
- **Key Operations**:
  - Transaction audit logging
  - Security event logging
  - Compliance reporting
  - Event streaming for monitoring

## Technology Stack

### Recommended Platform: Java Spring Boot
- **Framework**: Spring Boot 3.x with Spring Cloud
- **Database**: PostgreSQL with Spring Data JPA
- **Message Broker**: Apache Kafka for event streaming
- **API Gateway**: Spring Cloud Gateway
- **Service Discovery**: Consul or Eureka
- **Configuration**: Spring Cloud Config
- **Monitoring**: Micrometer with Prometheus/Grafana
- **Security**: Spring Security with OAuth2/JWT

### Alternative Considerations
- **Container Platform**: Docker + Kubernetes
- **Cloud Provider**: AWS/Azure/GCP with managed services
- **Caching**: Redis for session management
- **Circuit Breaker**: Resilience4j

## Service Dependencies

```
ATM Client/Terminal
       ↓
   API Gateway
       ↓
┌─────────────────────────────────────┐
│  Authentication Service             │
│  - Session management               │
│  - PIN verification                 │
└─────────────────────────────────────┘
       ↓ (authenticated requests)
┌─────────────────────────────────────┐
│  Account Service                    │
│  - Account validation               │
│  - Balance inquiries                │
└─────────────────────────────────────┘
       ↓ (for transactions)
┌─────────────────────────────────────┐
│  Transaction Service                │
│  - Withdrawal/Deposit/Transfer      │
│  - Business rules                   │
└─────────────────────────────────────┘
       ↓ (async events)
┌─────────────────────────────────────┐
│  Audit Service                      │
│  - Transaction logging              │
│  - Compliance records               │
└─────────────────────────────────────┘
```

## Data Ownership Matrix

| Data Type | Owning Service | Access Pattern |
|-----------|---------------|----------------|
| Account Records | Account Service | Direct ownership |
| Session State | Authentication Service | Direct ownership |
| Transaction History | Transaction Service | Direct ownership |
| Audit Logs | Audit Service | Direct ownership |
| PIN Verification | Authentication Service | HSM integration |
| Balance Information | Account Service | Cached in Transaction Service |

## API Contracts

### Authentication Service API

```yaml
openapi: 3.0.3
info:
  title: ATM Authentication Service
  version: 1.0.0
paths:
  /auth/card-insert:
    post:
      summary: Process card insertion
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CardInsertRequest'
      responses:
        '200':
          description: Card accepted
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CardInsertResponse'
        '404':
          description: Account not found
        '423':
          description: Account locked
  
  /auth/pin-verify:
    post:
      summary: Verify PIN
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/PinVerifyRequest'
      responses:
        '200':
          description: PIN verified successfully
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AuthenticationResponse'
        '401':
          description: Invalid PIN
        '423':
          description: Account locked after max attempts

components:
  schemas:
    CardInsertRequest:
      type: object
      required:
        - accountId
        - terminalId
      properties:
        accountId:
          type: string
          pattern: '^[A-Z0-9-]{8}$'
        terminalId:
          type: integer
        cardType:
          type: string
          enum: [MAGNETIC, EMV, CONTACTLESS]
    
    PinVerifyRequest:
      type: object
      required:
        - sessionId
        - encryptedPin
      properties:
        sessionId:
          type: string
          format: uuid
        encryptedPin:
          type: string
          description: ISO-0 PIN block from EPP
    
    AuthenticationResponse:
      type: object
      properties:
        sessionId:
          type: string
          format: uuid
        accountId:
          type: string
        expiresAt:
          type: string
          format: date-time
        remainingPinAttempts:
          type: integer
```

### Account Service API

```yaml
openapi: 3.0.3
info:
  title: ATM Account Service
  version: 1.0.0
paths:
  /accounts/{accountId}:
    get:
      summary: Get account information
      parameters:
        - name: accountId
          in: path
          required: true
          schema:
            type: string
      security:
        - BearerAuth: []
      responses:
        '200':
          description: Account information
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AccountInfo'
        '404':
          description: Account not found
  
  /accounts/{accountId}/balance:
    get:
      summary: Get account balance
      parameters:
        - name: accountId
          in: path
          required: true
          schema:
            type: string
      security:
        - BearerAuth: []
      responses:
        '200':
          description: Account balance
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/BalanceResponse'

components:
  schemas:
    AccountInfo:
      type: object
      properties:
        accountId:
          type: string
        holderName:
          type: string
        accountType:
          type: string
          enum: [CHECKING, SAVINGS, BUSINESS]
        status:
          type: string
          enum: [ACTIVE, FROZEN, LOCKED, CLOSED]
    
    BalanceResponse:
      type: object
      properties:
        balance:
          type: number
          format: decimal
          description: Current ledger balance
        availableBalance:
          type: number
          format: decimal
          description: Available balance for transactions
        currency:
          type: string
          default: USD
```

### Transaction Service API

```yaml
openapi: 3.0.3
info:
  title: ATM Transaction Service
  version: 1.0.0
paths:
  /transactions/withdraw:
    post:
      summary: Process withdrawal
      security:
        - BearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/WithdrawRequest'
      responses:
        '200':
          description: Withdrawal successful
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/TransactionResponse'
        '400':
          description: Invalid amount or insufficient funds
        '422':
          description: Transaction limit exceeded
  
  /transactions/deposit:
    post:
      summary: Process deposit
      security:
        - BearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/DepositRequest'
      responses:
        '200':
          description: Deposit successful
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/TransactionResponse'
  
  /transactions/transfer:
    post:
      summary: Process fund transfer
      security:
        - BearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/TransferRequest'
      responses:
        '200':
          description: Transfer successful
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/TransactionResponse'

components:
  schemas:
    WithdrawRequest:
      type: object
      required:
        - accountId
        - amount
      properties:
        accountId:
          type: string
        amount:
          type: number
          format: decimal
          minimum: 0.01
          maximum: 1000.00
    
    DepositRequest:
      type: object
      required:
        - accountId
        - amount
      properties:
        accountId:
          type: string
        amount:
          type: number
          format: decimal
          minimum: 0.01
          maximum: 50000.00
    
    TransferRequest:
      type: object
      required:
        - fromAccountId
        - toAccountId
        - amount
      properties:
        fromAccountId:
          type: string
        toAccountId:
          type: string
        amount:
          type: number
          format: decimal
          minimum: 0.01
          maximum: 25000.00
    
    TransactionResponse:
      type: object
      properties:
        transactionId:
          type: string
          format: uuid
        status:
          type: string
          enum: [SUCCESS, FAILED]
        newBalance:
          type: number
          format: decimal
        timestamp:
          type: string
          format: date-time
```

### Audit Service API

```yaml
openapi: 3.0.3
info:
  title: ATM Audit Service
  version: 1.0.0
paths:
  /audit/events:
    post:
      summary: Log audit event
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/AuditEvent'
      responses:
        '202':
          description: Event accepted for processing
  
  /audit/transactions/{accountId}:
    get:
      summary: Get transaction history
      parameters:
        - name: accountId
          in: path
          required: true
          schema:
            type: string
        - name: startDate
          in: query
          schema:
            type: string
            format: date
        - name: endDate
          in: query
          schema:
            type: string
            format: date
      security:
        - BearerAuth: []
      responses:
        '200':
          description: Transaction history
          content:
            application/json:
              schema:
                type: array
                items:
                  $ref: '#/components/schemas/TransactionAudit'

components:
  schemas:
    AuditEvent:
      type: object
      required:
        - eventType
        - accountId
        - terminalId
      properties:
        eventType:
          type: string
          enum: [WITHDRAWAL, DEPOSIT, TRANSFER_DR, TRANSFER_CR, BALANCE_INQ, SESSION_START, SESSION_END, PIN_FAIL, ACCOUNT_LOCKED]
        accountId:
          type: string
        destinationAccountId:
          type: string
        amount:
          type: number
          format: decimal
        balanceAfter:
          type: number
          format: decimal
        status:
          type: string
        terminalId:
          type: integer
        timestamp:
          type: string
          format: date-time
    
    TransactionAudit:
      type: object
      properties:
        transactionId:
          type: string
        eventType:
          type: string
        amount:
          type: number
          format: decimal
        balanceAfter:
          type: number
          format: decimal
        timestamp:
          type: string
          format: date-time
        terminalId:
          type: integer
        status:
          type: string
```

## Event-Driven Architecture

### Domain Events

1. **CardInserted** - Published by Authentication Service
2. **PinVerified** - Published by Authentication Service  
3. **SessionStarted** - Published by Authentication Service
4. **TransactionRequested** - Published by Transaction Service
5. **TransactionCompleted** - Published by Transaction Service
6. **AccountLocked** - Published by Authentication Service
7. **SessionEnded** - Published by Authentication Service

### Event Schema (Kafka Topics)

```json
{
  "topic": "atm.authentication.events",
  "events": ["CardInserted", "PinVerified", "SessionStarted", "AccountLocked", "SessionEnded"]
}

{
  "topic": "atm.transaction.events", 
  "events": ["TransactionRequested", "TransactionCompleted"]
}

{
  "topic": "atm.audit.events",
  "events": ["All events for audit trail"]
}
```

## Security Considerations

### Authentication & Authorization
- JWT tokens for service-to-service communication
- OAuth2 for external API access
- mTLS for inter-service communication
- HSM integration for PIN verification

### Data Protection
- Encryption at rest for sensitive data
- PCI DSS compliance for payment data
- Audit logging for all financial operations
- Rate limiting and fraud detection

## Deployment Architecture

### Container Strategy
```yaml
# docker-compose.yml example
version: '3.8'
services:
  auth-service:
    image: atm/auth-service:latest
    environment:
      - SPRING_PROFILES_ACTIVE=production
      - DATABASE_URL=postgresql://auth-db:5432/auth
    depends_on:
      - auth-db
      - kafka
  
  account-service:
    image: atm/account-service:latest
    environment:
      - SPRING_PROFILES_ACTIVE=production
      - DATABASE_URL=postgresql://account-db:5432/accounts
    depends_on:
      - account-db
      - kafka
  
  transaction-service:
    image: atm/transaction-service:latest
    environment:
      - SPRING_PROFILES_ACTIVE=production
      - DATABASE_URL=postgresql://transaction-db:5432/transactions
    depends_on:
      - transaction-db
      - kafka
  
  audit-service:
    image: atm/audit-service:latest
    environment:
      - SPRING_PROFILES_ACTIVE=production
      - DATABASE_URL=postgresql://audit-db:5432/audit
    depends_on:
      - audit-db
      - kafka
```

### Kubernetes Deployment
- Each service deployed as separate Deployment
- Service mesh (Istio) for traffic management
- Horizontal Pod Autoscaler for scaling
- ConfigMaps and Secrets for configuration
- Persistent Volumes for database storage

## Migration Strategy

### Phase 1: Strangler Fig Pattern
1. Deploy API Gateway in front of existing TAL system
2. Implement Authentication Service first
3. Route authentication requests to new service
4. Gradually migrate other services

### Phase 2: Data Migration
1. Set up dual-write pattern for data synchronization
2. Migrate data to new service databases
3. Switch read traffic to new services
4. Remove dual-write once validated

### Phase 3: Complete Migration
1. Migrate remaining TAL functionality
2. Decommission monolithic TAL system
3. Optimize service boundaries based on usage patterns

## Monitoring & Observability

### Metrics
- Business metrics: Transaction volume, success rates, response times
- Technical metrics: CPU, memory, database connections
- Custom metrics: PIN failure rates, account lockouts

### Logging
- Structured logging with correlation IDs
- Centralized log aggregation (ELK stack)
- Security event monitoring

### Tracing
- Distributed tracing with Jaeger/Zipkin
- Request correlation across services
- Performance bottleneck identification

## Conclusion

This microservices architecture provides:
- **Scalability**: Independent scaling of services based on load
- **Resilience**: Fault isolation and circuit breaker patterns
- **Maintainability**: Clear service boundaries and responsibilities
- **Compliance**: Audit trails and security controls
- **Cloud-Native**: Container-ready with modern technology stack

The design maintains the ACID transaction guarantees of the original TAL system while enabling cloud-native deployment patterns and improved operational characteristics.