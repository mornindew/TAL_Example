# Microservices Architecture

## Overview

This document defines the comprehensive microservices architecture for decomposing the monolithic TAL-based ATM transaction processing system into independently deployable, cloud-native services aligned with business capabilities.

## Service Boundaries

The microservices decomposition is based on Domain-Driven Design principles and business capability analysis of the original TAL system:

### Business Capability Mapping

| TAL Module | Business Capability | Target Microservice |
|------------|-------------------|-------------------|
| `CARDPIN.TAL` + `SESSION.TAL` | Authentication & Session Management | Authentication Service |
| `DBACCESS.TAL` (Account operations) | Account Management | Account Service |
| `TRANSACT.TAL` | Transaction Processing | Transaction Service |
| `LOGGER.TAL` + Audit operations | Audit & Compliance | Audit Service |

## Authentication Service

### Responsibility
- User authentication and authorization
- Session management
- PIN verification and card validation
- OAuth 2.0/OIDC integration for modern authentication flows
- JWT token issuance and validation

### Key Features
- **OAuth 2.0/OIDC Integration**: Full support for modern authentication protocols
- **Multi-factor Authentication**: PIN + card validation
- **Session State Management**: Distributed session handling
- **Security Compliance**: PCI DSS and banking security standards
- **HSM Integration**: Hardware Security Module for PIN verification

### Technology Stack
- **Runtime**: Java Spring Boot / Go
- **Authentication**: OAuth 2.0, OIDC, JWT
- **Session Store**: Redis Cluster
- **Security**: HSM integration, TLS 1.3
- **Database**: Cloud SQL for user credentials

## Account Service

### Responsibility
- Account data management
- Balance inquiries
- Account status and metadata
- Cloud SQL data access patterns
- Account lifecycle management

### Key Features
- **Cloud SQL Integration**: Optimized data access patterns for Google Cloud SQL
- **Read Replicas**: Distributed read operations for balance inquiries
- **Connection Pooling**: Efficient database connection management
- **Data Consistency**: ACID compliance for account operations
- **Caching Strategy**: Redis for frequently accessed account data

### Data Access Patterns
```yaml
Read Operations:
  - Connection Pool: 10-50 connections
  - Read Replicas: Geographic distribution
  - Cache-aside: Redis for balance data
  - Query Optimization: Indexed account lookups

Write Operations:
  - Primary Instance: Single writer
  - Transaction Isolation: READ_COMMITTED
  - Retry Logic: Exponential backoff
  - Deadlock Handling: Automatic retry
```

### Technology Stack
- **Runtime**: Java Spring Boot with JPA/Hibernate
- **Database**: Google Cloud SQL (PostgreSQL)
- **Caching**: Redis Cluster
- **Connection Pool**: HikariCP
- **Monitoring**: Cloud SQL Insights

## Transaction Service

### Responsibility
- Transaction processing (debit, credit, transfer)
- Distributed transaction coordination
- Business rule enforcement
- Transaction limits and validation
- Saga pattern implementation

### Key Features
- **Distributed Transaction Handling**: Saga pattern for cross-service transactions
- **Event Sourcing**: Complete transaction audit trail
- **Compensation Logic**: Automatic rollback for failed transactions
- **Idempotency**: Duplicate transaction prevention
- **Rate Limiting**: Transaction velocity controls

### Distributed Transaction Patterns
```yaml
Saga Orchestration:
  - Choreography: Event-driven coordination
  - Compensation: Automatic rollback logic
  - Timeout Handling: Circuit breaker pattern
  - State Management: Event store persistence

Transaction Types:
  - Withdrawal: Account Service → Transaction Service → Audit Service
  - Deposit: Account Service → Transaction Service → Audit Service  
  - Transfer: Account Service (2x) → Transaction Service → Audit Service
```

### Technology Stack
- **Runtime**: Java Spring Boot / Go
- **Event Store**: Apache Kafka
- **State Management**: PostgreSQL
- **Coordination**: Saga orchestration framework
- **Monitoring**: Distributed tracing

## Audit Service

### Responsibility
- Structured logging and audit trails
- Compliance reporting
- Security event monitoring
- Regulatory compliance (SOX, PCI DSS)
- Real-time fraud detection

### Key Features
- **Structured Logging**: JSON-formatted audit events
- **Compliance Reporting**: Automated regulatory reports
- **Real-time Monitoring**: Security event detection
- **Data Retention**: Configurable retention policies
- **Search and Analytics**: Full-text search capabilities

### Compliance Framework
```yaml
Audit Events:
  - Authentication: Login attempts, PIN failures
  - Transactions: All financial operations
  - Administrative: Account changes, system access
  - Security: Fraud detection, anomaly detection

Retention Policies:
  - Transaction Logs: 7 years
  - Security Events: 3 years
  - System Logs: 1 year
  - Compliance Reports: 10 years
```

### Technology Stack
- **Runtime**: Go / Java Spring Boot
- **Log Storage**: Google Cloud Logging
- **Analytics**: BigQuery
- **Search**: Elasticsearch
- **Monitoring**: Cloud Monitoring

## Event-Driven Communication

### Event Architecture
The microservices communicate through asynchronous events using Apache Kafka as the event backbone:

```yaml
Event Types:
  Authentication Events:
    - UserAuthenticated
    - SessionStarted
    - SessionEnded
    - AuthenticationFailed
    
  Account Events:
    - AccountCreated
    - AccountUpdated
    - AccountLocked
    - BalanceChanged
    
  Transaction Events:
    - TransactionInitiated
    - TransactionCompleted
    - TransactionFailed
    - TransactionCancelled
    
  Audit Events:
    - AuditLogCreated
    - ComplianceReportGenerated
    - SecurityAlertRaised
```

### Event Schema Registry
- **Schema Evolution**: Backward/forward compatibility
- **Versioning**: Semantic versioning for event schemas
- **Validation**: Automatic schema validation
- **Documentation**: Self-documenting event contracts

### Message Patterns
```yaml
Command Pattern:
  - Synchronous: REST API calls
  - Timeout: 5 seconds
  - Retry: 3 attempts with exponential backoff

Event Pattern:
  - Asynchronous: Kafka events
  - Delivery: At-least-once semantics
  - Ordering: Partition-based ordering
  - Dead Letter: Failed message handling
```

## Service Mesh Integration

### Istio Service Mesh Strategy

The microservices architecture leverages Istio service mesh for:

#### Traffic Management
- **Load Balancing**: Round-robin, least connection algorithms
- **Circuit Breaker**: Automatic failure detection and isolation
- **Retry Logic**: Configurable retry policies
- **Timeout Management**: Request timeout enforcement
- **Canary Deployments**: Gradual rollout strategies

#### Security
- **mTLS**: Automatic mutual TLS between services
- **Authorization Policies**: Fine-grained access control
- **Certificate Management**: Automatic certificate rotation
- **Network Policies**: Zero-trust networking

#### Observability
- **Distributed Tracing**: Jaeger integration
- **Metrics Collection**: Prometheus metrics
- **Service Topology**: Real-time service map
- **Performance Monitoring**: Latency and throughput tracking

### Sidecar Configuration
```yaml
Envoy Sidecar:
  - CPU: 100m-500m
  - Memory: 128Mi-512Mi
  - Network: Transparent proxy
  - Telemetry: Automatic metrics collection
```

## Cloud-Native Deployment

### Google Kubernetes Engine (GKE) Deployment Patterns

#### Cluster Architecture
```yaml
GKE Cluster Configuration:
  - Node Pools: Separate pools for each service type
  - Autoscaling: Horizontal Pod Autoscaler (HPA)
  - Resource Limits: CPU and memory quotas
  - Network Policy: Calico for network segmentation
  - Workload Identity: Google Cloud IAM integration
```

#### Service Deployment
```yaml
Authentication Service:
  - Replicas: 3-10 (based on load)
  - Resources: 500m CPU, 1Gi memory
  - Storage: Redis for session state
  - Scaling: CPU-based autoscaling

Account Service:
  - Replicas: 5-20 (read-heavy workload)
  - Resources: 1000m CPU, 2Gi memory
  - Storage: Cloud SQL connection pooling
  - Scaling: Custom metrics (DB connections)

Transaction Service:
  - Replicas: 3-15 (transaction volume)
  - Resources: 1000m CPU, 2Gi memory
  - Storage: Kafka for event sourcing
  - Scaling: Queue depth metrics

Audit Service:
  - Replicas: 2-5 (write-heavy, less critical)
  - Resources: 500m CPU, 1Gi memory
  - Storage: Cloud Logging, BigQuery
  - Scaling: Log volume metrics
```

#### Container Strategy
```yaml
Container Images:
  - Base Image: Distroless for security
  - Size Optimization: Multi-stage builds
  - Security Scanning: Automatic vulnerability scanning
  - Registry: Google Container Registry (GCR)

Health Checks:
  - Liveness: HTTP endpoint checks
  - Readiness: Dependency health validation
  - Startup: Graceful startup probes
```

#### Data Persistence
```yaml
Cloud SQL:
  - High Availability: Regional persistent disks
  - Backup Strategy: Automated daily backups
  - Read Replicas: Cross-region replication
  - Connection Security: Private IP, SSL/TLS

Redis Cluster:
  - Memory Store: Google Cloud Memorystore
  - Persistence: RDB + AOF
  - Clustering: Redis Cluster mode
  - Failover: Automatic failover
```

### DevOps and CI/CD
```yaml
GitOps Workflow:
  - Source Control: Git-based configuration
  - CI Pipeline: Cloud Build
  - CD Pipeline: ArgoCD for GitOps
  - Testing: Automated integration tests
  - Monitoring: Cloud Operations Suite

Security:
  - Image Scanning: Container Analysis API
  - Secrets Management: Google Secret Manager
  - RBAC: Kubernetes role-based access control
  - Network Security: VPC-native networking
```

## Migration Strategy

### Strangler Fig Pattern
1. **Phase 1**: Deploy new microservices alongside monolith
2. **Phase 2**: Route specific capabilities to microservices
3. **Phase 3**: Gradually migrate all functionality
4. **Phase 4**: Decommission monolithic TAL system

### Data Migration
- **Dual Write**: Write to both old and new systems
- **Data Synchronization**: Event-driven sync mechanisms
- **Validation**: Continuous data consistency checks
- **Rollback Plan**: Ability to revert to monolith

## Monitoring and Observability

### Metrics and Alerting
```yaml
Key Metrics:
  - Service Availability: 99.9% SLA target
  - Response Time: P95 < 200ms
  - Error Rate: < 0.1%
  - Transaction Throughput: Configurable limits

Alerting:
  - PagerDuty: Critical alerts
  - Slack: Warning notifications
  - Email: Daily summaries
  - Dashboard: Real-time monitoring
```

### Logging Strategy
```yaml
Structured Logging:
  - Format: JSON with correlation IDs
  - Levels: ERROR, WARN, INFO, DEBUG
  - Retention: Based on compliance requirements
  - Aggregation: Cloud Logging with BigQuery
```

This architecture provides a robust, scalable, and maintainable foundation for modernizing the legacy TAL-based ATM system while ensuring compliance with banking regulations and security standards.