# Microservices Architecture

This document provides a comprehensive overview of the ATM system's microservices architecture, including service boundaries, data flow, and design decisions.

## Architecture Overview

The ATM system has been decomposed from a monolithic TAL/NonStop application into a cloud-native microservices architecture running on Google Cloud Platform. The architecture follows Domain-Driven Design (DDD) principles to establish clear service boundaries based on business capabilities.

## Service Boundaries

The system is divided into four core microservices, each owning a specific business domain:

### 1. Account Service
**Domain:** Account Management  
**Responsibilities:**
- Account data management and CRUD operations
- PIN verification and security
- Account status management (active, locked, frozen)
- Balance inquiries and account validation
- Account locking/unlocking due to security events

**Data Ownership:**
- Account master data
- Account balances and available balances
- PIN hashes and security settings
- Account status and flags

### 2. Transaction Service
**Domain:** Financial Transaction Processing  
**Responsibilities:**
- Processing withdrawals, deposits, and transfers
- Transaction validation and business rule enforcement
- Transaction limit checking and compliance
- Transaction history and reporting
- Atomic multi-account operations (transfers)

**Data Ownership:**
- Transaction records and history
- Transaction limits and rules
- Daily transaction summaries
- Receipt generation data

### 3. Session Service
**Domain:** ATM Session Lifecycle  
**Responsibilities:**
- ATM session creation and management
- Session state machine transitions
- Authentication workflow coordination
- Session timeout and cleanup
- Pending transaction state management

**Data Ownership:**
- Active session data
- Session state and transitions
- Session events and audit trail
- Temporary transaction staging data

### 4. Audit Service
**Domain:** Audit Logging and Compliance  
**Responsibilities:**
- Comprehensive audit event recording
- Security event tracking and analysis
- Compliance reporting and data retention
- Event querying and forensic analysis
- Regulatory compliance management

**Data Ownership:**
- Audit events and logs
- Security events and incidents
- Compliance reports
- Event metadata and correlation data

## System Architecture Diagram

```mermaid
graph TB
    subgraph "External Layer"
        ATM[ATM Terminal]
        ADMIN[Admin Portal]
        MON[Monitoring Systems]
    end
    
    subgraph "API Gateway Layer"
        GW[API Gateway<br/>Kong/Istio]
    end
    
    subgraph "Microservices Layer"
        AS[Account Service<br/>:8080]
        TS[Transaction Service<br/>:8081]
        SS[Session Service<br/>:8082]
        AUS[Audit Service<br/>:8083]
    end
    
    subgraph "Data Layer"
        PG[(Cloud SQL<br/>PostgreSQL)]
        REDIS[(Cloud Memorystore<br/>Redis)]
        KAFKA[Cloud Pub/Sub<br/>Kafka]
    end
    
    subgraph "Infrastructure Layer"
        GKE[Google Kubernetes Engine]
        LB[Cloud Load Balancer]
        IAM[Cloud IAM]
        KMS[Cloud KMS]
        LOG[Cloud Logging]
        MON_SVC[Cloud Monitoring]
    end
    
    ATM --> LB
    ADMIN --> LB
    LB --> GW
    
    GW --> AS
    GW --> TS
    GW --> SS
    GW --> AUS
    
    AS --> PG
    TS --> PG
    SS --> PG
    AUS --> PG
    
    AS --> REDIS
    SS --> REDIS
    
    AS --> KAFKA
    TS --> KAFKA
    SS --> KAFKA
    AUS --> KAFKA
    
    MON --> MON_SVC
    
    GKE --> AS
    GKE --> TS
    GKE --> SS
    GKE --> AUS
```

## Data Flow

### Typical ATM Transaction Flow

```mermaid
sequenceDiagram
    participant ATM as ATM Terminal
    participant GW as API Gateway
    participant SS as Session Service
    participant AS as Account Service
    participant TS as Transaction Service
    participant AUS as Audit Service
    participant DB as PostgreSQL
    participant KAFKA as Event Bus
    
    Note over ATM,KAFKA: 1. Session Creation
    ATM->>GW: POST /sessions (card data)
    GW->>SS: Create session
    SS->>AS: Validate account
    AS->>DB: Query account
    DB-->>AS: Account data
    AS-->>SS: Account valid
    SS->>DB: Store session
    SS->>KAFKA: SessionStarted event
    KAFKA->>AUS: Consume event
    SS-->>GW: Session created
    GW-->>ATM: Session ID
    
    Note over ATM,KAFKA: 2. PIN Authentication
    ATM->>GW: POST /sessions/{id}/authenticate
    GW->>SS: Authenticate session
    SS->>AS: Verify PIN
    AS->>DB: Check PIN hash
    DB-->>AS: PIN verification result
    AS->>KAFKA: AuthenticationEvent
    AS-->>SS: PIN verified
    SS->>DB: Update session state
    SS->>KAFKA: SessionAuthenticated event
    SS-->>GW: Authentication success
    GW-->>ATM: Authenticated
    
    Note over ATM,KAFKA: 3. Transaction Processing
    ATM->>GW: POST /transactions/withdraw
    GW->>TS: Process withdrawal
    TS->>SS: Validate session
    SS-->>TS: Session valid
    TS->>AS: Check balance
    AS->>DB: Query account balance
    DB-->>AS: Current balance
    AS-->>TS: Balance sufficient
    TS->>AS: Debit account
    AS->>DB: Update balance
    AS->>KAFKA: BalanceUpdated event
    TS->>DB: Record transaction
    TS->>KAFKA: TransactionCompleted event
    KAFKA->>AUS: Consume events
    TS-->>GW: Transaction success
    GW-->>ATM: Withdrawal complete
    
    Note over ATM,KAFKA: 4. Session Termination
    ATM->>GW: DELETE /sessions/{id}
    GW->>SS: End session
    SS->>DB: Update session
    SS->>KAFKA: SessionEnded event
    KAFKA->>AUS: Consume event
    SS-->>GW: Session ended
    GW-->>ATM: Session terminated
```

## Technology Stack

### Runtime Platform
- **Container Orchestration:** Google Kubernetes Engine (GKE)
- **Service Mesh:** Istio for traffic management and security
- **API Gateway:** Kong or Istio Gateway for external traffic

### Programming Languages & Frameworks
- **Services:** Java with Spring Boot or Go with Gin framework
- **API Documentation:** OpenAPI 3.0 specifications
- **Configuration:** Kubernetes ConfigMaps and Secrets

### Data Storage
- **Primary Database:** Cloud SQL PostgreSQL with read replicas
- **Caching:** Cloud Memorystore Redis for session and account caching
- **Event Streaming:** Cloud Pub/Sub or Apache Kafka on GKE

### Security
- **Authentication:** JWT tokens with Cloud IAM integration
- **Encryption:** Cloud KMS for key management
- **Secrets:** Google Secret Manager
- **Network Security:** VPC with private subnets and firewall rules

### Observability
- **Logging:** Cloud Logging with structured JSON logs
- **Monitoring:** Cloud Monitoring with custom metrics
- **Tracing:** Cloud Trace or Jaeger for distributed tracing
- **Alerting:** Cloud Monitoring alerts with PagerDuty integration

## Design Principles

### 1. Domain-Driven Design (DDD)
- Services are organized around business capabilities
- Each service owns its data and business logic
- Clear bounded contexts prevent data coupling
- Ubiquitous language shared within each domain

### 2. Database per Service
- Each microservice has its own database schema
- No direct database access between services
- Data consistency through eventual consistency and events
- Service autonomy and independent scaling

### 3. API-First Design
- All service interactions through well-defined APIs
- OpenAPI specifications for contract-first development
- Versioning strategy for backward compatibility
- Comprehensive API documentation and testing

### 4. Event-Driven Architecture
- Asynchronous communication through events
- Loose coupling between services
- Event sourcing for audit trail and state reconstruction
- Eventual consistency across service boundaries

### 5. Resilience Patterns
- Circuit breakers for fault tolerance
- Retry mechanisms with exponential backoff
- Bulkhead pattern for resource isolation
- Graceful degradation and fallback strategies

## Deployment Architecture

### Kubernetes Deployment

```yaml
# Example deployment structure
namespaces:
  - atm-system-prod
  - atm-system-staging
  - atm-system-dev

services:
  account-service:
    replicas: 3
    resources:
      requests: { cpu: 500m, memory: 1Gi }
      limits: { cpu: 1000m, memory: 2Gi }
    
  transaction-service:
    replicas: 5
    resources:
      requests: { cpu: 1000m, memory: 2Gi }
      limits: { cpu: 2000m, memory: 4Gi }
    
  session-service:
    replicas: 3
    resources:
      requests: { cpu: 500m, memory: 1Gi }
      limits: { cpu: 1000m, memory: 2Gi }
    
  audit-service:
    replicas: 2
    resources:
      requests: { cpu: 500m, memory: 1Gi }
      limits: { cpu: 1000m, memory: 2Gi }
```

### Infrastructure Components

```yaml
databases:
  postgresql:
    instance_type: db-custom-4-16384  # 4 vCPU, 16GB RAM
    storage: 500GB SSD
    replicas: 2 read replicas
    backup_retention: 30 days
    
  redis:
    instance_type: standard-4  # 4GB memory
    replicas: 3 nodes
    persistence: enabled
    
messaging:
  kafka:
    brokers: 3
    instance_type: n1-standard-2
    storage: 100GB SSD per broker
    replication_factor: 3
```

## Security Architecture

### Authentication & Authorization Flow

```mermaid
graph LR
    subgraph "External"
        ATM[ATM Terminal]
        CERT[Client Certificate]
    end
    
    subgraph "Edge Security"
        LB[Load Balancer<br/>TLS Termination]
        WAF[Web Application Firewall]
    end
    
    subgraph "API Gateway"
        GW[API Gateway<br/>JWT Validation]
        RATE[Rate Limiting]
    end
    
    subgraph "Service Mesh"
        ISTIO[Istio Proxy<br/>mTLS]
    end
    
    subgraph "Services"
        SVC[Microservices<br/>RBAC]
    end
    
    ATM --> CERT
    CERT --> LB
    LB --> WAF
    WAF --> GW
    GW --> RATE
    RATE --> ISTIO
    ISTIO --> SVC
```

### Security Controls

1. **Network Security**
   - VPC with private subnets for services
   - Firewall rules restricting traffic
   - Network policies in Kubernetes

2. **Application Security**
   - mTLS between all services
   - JWT tokens for authentication
   - RBAC for authorization
   - Input validation and sanitization

3. **Data Security**
   - Encryption at rest using Cloud KMS
   - Encryption in transit with TLS 1.3
   - Field-level encryption for sensitive data
   - Regular key rotation

4. **Compliance**
   - PCI DSS compliance for payment data
   - SOX compliance for financial reporting
   - GDPR compliance for data privacy
   - Regular security audits and penetration testing

## Scalability & Performance

### Horizontal Scaling Strategy

```yaml
autoscaling:
  account-service:
    min_replicas: 2
    max_replicas: 10
    target_cpu: 70%
    target_memory: 80%
    
  transaction-service:
    min_replicas: 3
    max_replicas: 20
    target_cpu: 60%
    target_memory: 75%
    custom_metrics:
      - transactions_per_second > 100
```

### Performance Optimizations

1. **Caching Strategy**
   - Account data cached in Redis (TTL: 5 minutes)
   - Session state cached in Redis
   - Database query result caching
   - CDN for static content

2. **Database Optimization**
   - Read replicas for query distribution
   - Connection pooling with PgBouncer
   - Optimized indexes for common queries
   - Partitioning for large tables

3. **Asynchronous Processing**
   - Event-driven architecture for non-critical operations
   - Background job processing for reports
   - Bulk operations for data synchronization

## Monitoring & Observability

### Key Metrics

```yaml
business_metrics:
  - transactions_per_second
  - transaction_success_rate
  - average_transaction_amount
  - active_sessions_count
  - account_lockout_rate

technical_metrics:
  - service_response_time_p99
  - service_error_rate
  - database_connection_pool_usage
  - kafka_consumer_lag
  - memory_usage_percentage

security_metrics:
  - failed_authentication_attempts
  - suspicious_activity_alerts
  - security_event_count
  - compliance_violations
```

### Alerting Strategy

```yaml
critical_alerts:
  - service_down: immediate
  - high_error_rate: 5 minutes
  - database_connection_failure: immediate
  - security_breach: immediate

warning_alerts:
  - high_response_time: 15 minutes
  - resource_usage_high: 30 minutes
  - kafka_consumer_lag: 10 minutes
```

## Migration Strategy

### Phase 1: Infrastructure Setup
- Set up GKE cluster and networking
- Deploy databases and messaging infrastructure
- Implement monitoring and logging

### Phase 2: Service Development
- Develop and test individual microservices
- Implement API contracts and event schemas
- Set up CI/CD pipelines

### Phase 3: Gradual Migration
- Deploy services in parallel with existing system
- Implement feature flags for gradual rollout
- Monitor and validate functionality

### Phase 4: Full Cutover
- Switch traffic to new microservices
- Decommission legacy TAL system
- Optimize performance and scaling

## Disaster Recovery

### Backup Strategy
- Database backups every 4 hours with 30-day retention
- Cross-region replication for critical data
- Event store backups for audit trail reconstruction

### Recovery Procedures
- RTO (Recovery Time Objective): 4 hours
- RPO (Recovery Point Objective): 1 hour
- Automated failover for database and messaging
- Blue-green deployment for zero-downtime updates

This microservices architecture provides a scalable, resilient, and maintainable foundation for the ATM system while ensuring compliance with banking regulations and security requirements.