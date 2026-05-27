# Service Dependencies

This document outlines the dependencies and interactions between the ATM microservices.

## Service Overview

The ATM system is decomposed into four core microservices:

1. **Account Service** - Manages account data and operations
2. **Transaction Service** - Processes financial transactions
3. **Session Service** - Handles ATM session lifecycle
4. **Audit Service** - Records audit events and compliance data

## Service Dependencies

### Account Service
**Port:** 8080  
**Database:** PostgreSQL (accounts schema)  
**Dependencies:**
- **Audit Service** (async) - Records account-related events
- **Redis** - Caching account data and PIN verification results

**Provides:**
- Account information retrieval
- Account balance queries
- PIN verification
- Account locking/unlocking

**Consumed by:**
- Transaction Service
- Session Service
- API Gateway

### Transaction Service
**Port:** 8081  
**Database:** PostgreSQL (transactions schema)  
**Dependencies:**
- **Account Service** (sync) - Account validation and balance updates
- **Audit Service** (async) - Transaction audit logging
- **Session Service** (sync) - Session validation
- **Message Queue** (Apache Kafka) - Event publishing

**Provides:**
- Withdrawal processing
- Deposit processing
- Transfer processing
- Transaction history

**Consumed by:**
- API Gateway
- Session Service (for transaction status)

### Session Service
**Port:** 8082  
**Database:** PostgreSQL (sessions schema) + Redis (session cache)  
**Dependencies:**
- **Account Service** (sync) - PIN verification and account validation
- **Audit Service** (async) - Session event logging
- **Redis** - Session state caching

**Provides:**
- Session creation and management
- Authentication handling
- Session state transitions
- Session timeout management

**Consumed by:**
- Transaction Service
- API Gateway

### Audit Service
**Port:** 8083  
**Database:** PostgreSQL (audit schema)  
**Dependencies:**
- **Message Queue** (Apache Kafka) - Event consumption
- **Elasticsearch** - Log aggregation and search

**Provides:**
- Audit event recording
- Security event tracking
- Compliance reporting
- Event querying and analysis

**Consumed by:**
- All other services (async)
- Compliance systems
- Monitoring tools

## Dependency Graph

```mermaid
graph TD
    A[API Gateway] --> B[Account Service]
    A --> C[Transaction Service]
    A --> D[Session Service]
    A --> E[Audit Service]
    
    C --> B
    C --> D
    C --> E
    
    D --> B
    D --> E
    
    B --> E
    
    F[PostgreSQL] --> B
    F --> C
    F --> D
    F --> E
    
    G[Redis] --> B
    G --> D
    
    H[Kafka] --> C
    H --> E
    
    I[Elasticsearch] --> E
```

## Communication Patterns

### Synchronous Communication (HTTP/REST)
- **API Gateway → Services**: All external requests
- **Transaction Service → Account Service**: Balance checks and updates
- **Transaction Service → Session Service**: Session validation
- **Session Service → Account Service**: PIN verification

### Asynchronous Communication (Events)
- **All Services → Audit Service**: Audit events via Kafka
- **Transaction Service → External Systems**: Transaction completion events
- **Account Service → External Systems**: Account status changes

## Data Flow

### Typical ATM Transaction Flow

1. **Session Creation**
   ```
   ATM Terminal → API Gateway → Session Service
   Session Service → Account Service (validate account)
   Session Service → Audit Service (session start event)
   ```

2. **PIN Authentication**
   ```
   ATM Terminal → API Gateway → Session Service
   Session Service → Account Service (verify PIN)
   Account Service → Audit Service (authentication event)
   ```

3. **Transaction Processing**
   ```
   ATM Terminal → API Gateway → Transaction Service
   Transaction Service → Session Service (validate session)
   Transaction Service → Account Service (check balance)
   Transaction Service → Account Service (update balance)
   Transaction Service → Audit Service (transaction event)
   ```

4. **Session Termination**
   ```
   ATM Terminal → API Gateway → Session Service
   Session Service → Audit Service (session end event)
   ```

## Failure Handling

### Circuit Breaker Patterns
- **Transaction Service → Account Service**: 5 failures trigger circuit breaker
- **Session Service → Account Service**: 3 failures trigger circuit breaker
- **All Services → Audit Service**: Best effort, no circuit breaker (async)

### Retry Policies
- **Synchronous calls**: 3 retries with exponential backoff
- **Database operations**: 2 retries with linear backoff
- **Event publishing**: 5 retries with exponential backoff

### Fallback Strategies
- **Account Service unavailable**: Transaction Service returns cached balance (read-only)
- **Session Service unavailable**: Transaction Service validates session locally (limited time)
- **Audit Service unavailable**: Events queued in local buffer for later processing

## Security Dependencies

### Authentication Flow
```
Client → API Gateway (JWT validation)
API Gateway → Services (service-to-service token)
Services → Database (connection pooling with auth)
```

### Authorization Matrix
| Service | Account | Transaction | Session | Audit |
|---------|---------|-------------|---------|-------|
| Account Service | ✓ | Read | Read | Write |
| Transaction Service | Read/Write | ✓ | Read | Write |
| Session Service | Read | Read | ✓ | Write |
| Audit Service | Read | Read | Read | ✓ |

## Monitoring Dependencies

### Health Check Chain
- API Gateway checks all services every 30s
- Services check their dependencies every 60s
- Database connection pools monitored continuously

### Metrics Collection
- **Prometheus**: Scrapes metrics from all services
- **Jaeger**: Distributed tracing across service calls
- **ELK Stack**: Centralized logging and analysis

## Deployment Dependencies

### Infrastructure Requirements
- **Kubernetes cluster**: Minimum 3 nodes
- **PostgreSQL cluster**: Primary + 2 replicas
- **Redis cluster**: 3 nodes with sentinel
- **Kafka cluster**: 3 brokers with Zookeeper
- **Load balancer**: For API Gateway high availability

### Service Startup Order
1. Infrastructure services (PostgreSQL, Redis, Kafka)
2. Audit Service (event consumer)
3. Account Service (core dependency)
4. Session Service (depends on Account)
5. Transaction Service (depends on Account and Session)
6. API Gateway (depends on all services)

## Configuration Dependencies

### Environment Variables
- **Database connections**: Shared connection string format
- **Service discovery**: Kubernetes service names
- **Security**: Shared JWT signing keys
- **Monitoring**: Common tracing and metrics configuration

### ConfigMaps and Secrets
- **Database credentials**: Shared across services
- **API keys**: Service-specific secrets
- **TLS certificates**: Shared CA and service-specific certs
- **Feature flags**: Centralized configuration