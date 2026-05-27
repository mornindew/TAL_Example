# Microservices Decomposition Strategy

## Overview
This document outlines the decomposition strategy for migrating the NonStop ATM system from monolithic TAL modules to cloud-native microservices. The decomposition preserves existing business logic while enabling independent scaling, deployment, and technology evolution.

## Service Boundaries

### Transaction Service
**Source Module**: TRANSACT.TAL  
**Responsibility**: Core banking transaction operations

#### Capabilities
- Account debit/credit operations with ACID guarantees
- Inter-account fund transfers
- PIN verification and authentication
- Balance inquiry operations
- Transaction limit enforcement
- Business rule validation

#### Key Procedures Migrated
- `VERIFY_PIN`: PIN authentication logic
- `DEBIT_ACCOUNT`: Withdrawal processing with TMF transactions
- `CREDIT_ACCOUNT`: Deposit processing with audit trail
- `TRANSFER_FUNDS`: Atomic inter-account transfers
- `GET_ACCOUNT_BALANCE`: Read-only balance inquiries

#### Service Characteristics
- **Stateless**: No session state maintained
- **High Consistency**: ACID transaction requirements
- **Security Critical**: Handles financial transactions
- **Audit Required**: Complete transaction audit trail

### Session Service
**Source Module**: SESSION.TAL  
**Responsibility**: ATM session state management and transaction lifecycle

#### Capabilities
- Session state machine management
- TMF transaction lifecycle coordination
- PIN attempt tracking and lockout enforcement
- Session timeout and cleanup
- Multi-terminal session isolation

#### Key Procedures Migrated
- `INIT_SESSION`: Session initialization and cleanup
- `SET_SESSION_ACCOUNT`: Account association with session
- `ADVANCE_SESSION_STATE`: State transition management
- `BEGIN_TMF_TRANSACTION`: Transaction context creation
- `COMMIT_TMF_TRANSACTION`: Transaction commit coordination
- `ABORT_TMF_TRANSACTION`: Transaction rollback handling
- `INCREMENT_PIN_ATTEMPTS`: Security failure tracking

#### Service Characteristics
- **Stateful**: Maintains session context
- **Session Scoped**: One session per ATM terminal
- **Coordination Role**: Orchestrates transaction flows
- **Security Enforcement**: PIN attempt limits and timeouts

### Database Service
**Source Module**: DBACCESS.TAL  
**Responsibility**: Data persistence and Enscribe file operations

#### Capabilities
- Account record CRUD operations
- Audit log management
- Enscribe file system abstraction
- Record locking and concurrency control
- Data consistency enforcement

#### Key Procedures Migrated
- `READ_ACCOUNT_RECORD`: Non-locking account reads
- `READ_ACCOUNT_FOR_UPDATE`: Locking reads for updates
- `UPDATE_ACCOUNT_RECORD`: In-place record updates
- `WRITE_AUDIT_RECORD`: Audit trail persistence
- `BUILD_AUDIT_REC`: Audit record construction
- `OPEN_ACCOUNT_DB`: Database connection management

#### Service Characteristics
- **Data Layer**: Encapsulates all data access
- **ACID Compliant**: Supports TMF transaction semantics
- **Legacy Bridge**: Maintains Enscribe compatibility
- **Migration Ready**: Abstraction enables database migration

## Data Consistency

### ACID Transaction Patterns

#### Single-Service Transactions
- **Transaction Service**: Uses Database Service for atomic account updates
- **Pattern**: Begin → Read-Lock → Validate → Update → Audit → Commit
- **Rollback**: Automatic on any failure within transaction boundary

#### Cross-Service Coordination
- **Session Service**: Coordinates transaction lifecycle across services
- **Pattern**: Session begins TMF → calls Transaction Service → Session commits/aborts
- **Consistency**: TMF transaction spans all participating services

#### Distributed Transaction Challenges
- **Legacy TMF**: NonStop TMF provides ACID across Enscribe files
- **Cloud Migration**: Replace TMF with Saga pattern or 2PC
- **Compensation**: Implement compensating transactions for rollback

### Saga Pattern Implementation

#### Transaction Orchestration
```
Session Service (Orchestrator)
├── Begin Transaction Context
├── Call Transaction Service (Debit Account)
├── Call Database Service (Write Audit)
├── Commit or Compensate
└── End Transaction Context
```

#### Compensation Actions
- **Debit Compensation**: Credit account with original amount
- **Audit Compensation**: Write compensating audit record
- **Session Compensation**: Reset session state to previous

#### Saga State Management
- **Saga Log**: Persistent log of saga execution steps
- **Recovery**: Replay saga from log on service restart
- **Timeout**: Automatic compensation on step timeout

## Service Communication

### Synchronous Communication
- **Transaction Operations**: RESTful APIs for immediate consistency
- **Session Management**: Direct service calls for state coordination
- **Database Operations**: Synchronous for ACID compliance

### Asynchronous Communication
- **Audit Events**: Event-driven audit log processing
- **Monitoring Events**: EMS events for system monitoring
- **Notification Events**: Account status changes, security alerts

### API Design Principles
- **Resource-Oriented**: REST APIs with clear resource boundaries
- **Idempotent Operations**: Safe retry semantics for network failures
- **Versioned Contracts**: API versioning for backward compatibility
- **Error Handling**: Consistent error response formats

## Migration Strategy

### Strangler Fig Pattern

#### Phase 1: Service Extraction
1. **Database Service**: Extract DBACCESS.TAL as first service
2. **API Gateway**: Route database calls through service layer
3. **Legacy Integration**: Maintain TAL module compatibility

#### Phase 2: Business Logic Migration
1. **Transaction Service**: Extract TRANSACT.TAL procedures
2. **Session Service**: Extract SESSION.TAL state management
3. **Gradual Cutover**: Route operations to microservices

#### Phase 3: Legacy Retirement
1. **Complete Migration**: All operations through microservices
2. **TAL Module Retirement**: Remove original TAL modules
3. **Infrastructure Migration**: Move to cloud-native platform

### Data Migration Strategy

#### Dual-Write Pattern
- **Legacy System**: Continue writing to Enscribe files
- **New System**: Simultaneously write to cloud database
- **Consistency Check**: Validate data consistency between systems
- **Cutover**: Switch reads to new system when consistent

#### Event Sourcing Migration
- **Event Capture**: Capture all Enscribe file changes as events
- **Event Replay**: Rebuild cloud database from event stream
- **Incremental Sync**: Process ongoing changes as events
- **Validation**: Compare legacy and cloud data for consistency

## Technology Mapping

### NonStop to Cloud Native

#### TMF Transaction Management
- **Legacy**: NonStop TMF with Enscribe files
- **Cloud**: Distributed transaction coordinator (Saga, 2PC)
- **Bridge**: TMF adapter service during migration

#### Enscribe File System
- **Legacy**: Key-sequenced Enscribe files
- **Cloud**: Relational database with ACID properties
- **Migration**: Schema mapping and data transformation

#### Guardian Security
- **Legacy**: Guardian file system security
- **Cloud**: OAuth 2.0, JWT tokens, RBAC
- **Migration**: Identity mapping and authorization translation

#### EMS Event Management
- **Legacy**: NonStop EMS console
- **Cloud**: Structured logging, metrics, distributed tracing
- **Migration**: Event format transformation and routing

### Service Technology Stack

#### Transaction Service
- **Runtime**: Java/Spring Boot or .NET Core
- **Database**: PostgreSQL with ACID compliance
- **Messaging**: Apache Kafka for audit events
- **Security**: OAuth 2.0, HSM integration for PIN verification

#### Session Service
- **Runtime**: Node.js or Go for low latency
- **State Store**: Redis for session state
- **Cache**: In-memory session cache with persistence
- **Coordination**: Distributed lock manager

#### Database Service
- **Runtime**: Java/Spring Boot with JPA
- **Database**: PostgreSQL with connection pooling
- **Migration**: Flyway for schema versioning
- **Monitoring**: Database performance metrics

## Operational Considerations

### Monitoring and Observability
- **Distributed Tracing**: Trace transactions across service boundaries
- **Metrics Collection**: Business and technical metrics per service
- **Log Aggregation**: Centralized logging with correlation IDs
- **Health Checks**: Service health and dependency monitoring

### Security Architecture
- **Service-to-Service**: mTLS for internal communication
- **API Gateway**: Authentication and authorization enforcement
- **Secrets Management**: Centralized secret storage and rotation
- **Audit Logging**: Security event logging and SIEM integration

### Deployment Strategy
- **Containerization**: Docker containers for service packaging
- **Orchestration**: Kubernetes for service deployment and scaling
- **CI/CD Pipeline**: Automated testing and deployment
- **Blue-Green Deployment**: Zero-downtime service updates

### Disaster Recovery
- **Data Replication**: Cross-region database replication
- **Service Redundancy**: Multi-AZ service deployment
- **Backup Strategy**: Automated backup and restore procedures
- **Failover Testing**: Regular disaster recovery testing

## Performance Considerations

### Scalability Patterns
- **Horizontal Scaling**: Scale services independently based on load
- **Database Sharding**: Partition account data by account ID ranges
- **Read Replicas**: Scale read operations with eventual consistency
- **Caching Strategy**: Multi-level caching for frequently accessed data

### Latency Optimization
- **Service Colocation**: Deploy related services in same region
- **Connection Pooling**: Reuse database connections across requests
- **Async Processing**: Offload non-critical operations to background
- **Circuit Breakers**: Fail fast on service dependencies

### Capacity Planning
- **Load Testing**: Simulate ATM transaction volumes
- **Auto-Scaling**: Automatic service scaling based on metrics
- **Resource Monitoring**: Track CPU, memory, and I/O utilization
- **Capacity Forecasting**: Predict resource needs based on growth

## Risk Mitigation

### Migration Risks
- **Data Consistency**: Implement comprehensive validation and reconciliation
- **Performance Degradation**: Extensive load testing before cutover
- **Service Dependencies**: Minimize coupling between services
- **Rollback Strategy**: Maintain ability to rollback to legacy system

### Operational Risks
- **Service Failures**: Implement circuit breakers and bulkheads
- **Data Loss**: Multiple backup strategies and point-in-time recovery
- **Security Breaches**: Defense in depth and zero-trust architecture
- **Compliance Violations**: Maintain audit trails and regulatory controls