# Business Logic Specifications for ATM Microservices Migration

## Overview
This directory contains comprehensive business logic specifications extracted from the NonStop ATM system TAL modules. These specifications serve as functional requirements for the cloud-native microservices rewrite, ensuring that all critical business logic, transaction flows, and data structures are preserved during the migration.

## Document Structure

### Core Service Specifications
- **[transaction-service-spec.md](transaction-service-spec.md)**: Business rules and transaction flows from TRANSACT.TAL
- **[session-service-spec.md](session-service-spec.md)**: Session management and TMF lifecycle from SESSION.TAL  
- **[database-service-spec.md](database-service-spec.md)**: Data structures and persistence operations from DBACCESS.TAL
- **[system-constants.md](system-constants.md)**: System constants and definitions from ATMDEF.TAL

### Architecture and Migration
- **[api-contracts.json](api-contracts.json)**: RESTful API specifications for each service boundary
- **[microservices-decomposition.md](microservices-decomposition.md)**: Service decomposition strategy and migration approach

## Business Logic Extraction Summary

### TRANSACT.TAL → Transaction Service
**Key Business Rules Extracted:**
- Transaction amount limits (withdrawal: $1,000, deposit: $50,000, transfer: $25,000)
- PIN verification with HSM integration requirements
- Insufficient funds validation with available balance checks
- ACID transaction patterns using TMF (Transaction Monitoring Facility)
- Comprehensive audit trail for regulatory compliance

**Critical Procedures Documented:**
- `VERIFY_PIN`: Authentication logic with lockout after 3 failed attempts
- `DEBIT_ACCOUNT`: Withdrawal processing with business rule validation
- `CREDIT_ACCOUNT`: Deposit processing with limit enforcement
- `TRANSFER_FUNDS`: Atomic inter-account transfers within single TMF transaction
- `GET_ACCOUNT_BALANCE`: Read-only balance inquiries

### SESSION.TAL → Session Service
**Key Management Flows Extracted:**
- ATM session state machine with 9 distinct states (IDLE → CARD_READ → PIN_ENTRY → AUTHED → etc.)
- TMF transaction lifecycle coordination across service boundaries
- PIN attempt tracking with automatic account lockout
- Session timeout and cleanup procedures
- Multi-terminal session isolation

**Critical Procedures Documented:**
- `INIT_SESSION`: Session initialization and state reset
- `BEGIN_TMF_TRANSACTION`: Transaction context creation and coordination
- `COMMIT_TMF_TRANSACTION`: Atomic commit across multiple services
- `ABORT_TMF_TRANSACTION`: Rollback and cleanup on failures
- `END_SESSION`: Clean session termination with audit logging

### DBACCESS.TAL → Database Service
**Key Data Structures Extracted:**
- `account_rec`: 80-byte account record with balance, PIN block, and status fields
- `audit_rec`: 64-byte audit record with transaction details and timestamps
- `session_rec`: 48-byte session state record for in-memory management

**Critical Operations Documented:**
- `READ_ACCOUNT_RECORD`: Non-locking reads for balance inquiries
- `READ_ACCOUNT_FOR_UPDATE`: Exclusive locking reads for updates
- `UPDATE_ACCOUNT_RECORD`: In-place record updates within TMF transactions
- `WRITE_AUDIT_RECORD`: Immutable audit trail persistence
- Enscribe file management with key-sequenced access patterns

### ATMDEF.TAL → System Constants
**Key Constants Extracted:**
- Status codes for consistent error handling across services
- Transaction type codes for audit categorization
- Business limit constants for rule enforcement
- Session state constants for state machine implementation
- File system constants for data persistence

## Service Boundary Analysis

### Natural Decomposition Points
The existing TAL module boundaries provide excellent service decomposition points:

1. **Transaction Service**: Encapsulates all business logic and financial operations
2. **Session Service**: Manages state and coordinates transaction flows
3. **Database Service**: Abstracts data persistence and provides migration path

### Cross-Service Dependencies
- **Session → Transaction**: Session service orchestrates transaction operations
- **Transaction → Database**: Transaction service uses database for persistence
- **Session → Database**: Session service writes audit records for lifecycle events

### Data Consistency Patterns
- **ACID Compliance**: Preserved through distributed transaction patterns (Saga)
- **Audit Trail**: Maintained across service boundaries with correlation IDs
- **State Management**: Session state isolated per terminal, transaction state within TMF boundaries

## API Contract Specifications

### RESTful Service APIs
Each service exposes RESTful APIs that map directly to the original TAL procedures:

- **Transaction Service**: 5 endpoints covering all financial operations
- **Session Service**: 11 endpoints for complete session lifecycle management  
- **Database Service**: 7 endpoints for data access abstraction

### Error Handling
- Consistent status code mapping from TAL STATUS_* constants
- Structured error responses with descriptive messages
- Idempotent operations for safe retry semantics

## Migration Strategy

### Strangler Fig Pattern
1. **Phase 1**: Extract Database Service as abstraction layer
2. **Phase 2**: Migrate Transaction and Session Services
3. **Phase 3**: Retire original TAL modules

### Data Consistency During Migration
- **Dual-Write Pattern**: Maintain consistency between legacy and cloud systems
- **Event Sourcing**: Capture all changes for replay and validation
- **Gradual Cutover**: Service-by-service migration with rollback capability

### Technology Mapping
- **TMF → Saga Pattern**: Distributed transaction coordination
- **Enscribe → PostgreSQL**: Relational database with ACID properties
- **Guardian Security → OAuth 2.0**: Modern authentication and authorization
- **EMS Events → Structured Logging**: Observability and monitoring

## Compliance and Security

### Regulatory Requirements
- Complete audit trail preservation during migration
- Financial transaction integrity maintained across service boundaries
- Data retention policies enforced in cloud environment

### Security Considerations
- PIN verification through HSM integration
- Service-to-service authentication with mTLS
- Secrets management for database credentials and API keys
- Zero-trust architecture for cloud deployment

## Quality Assurance

### Test Coverage
- Comprehensive test suite validates all acceptance criteria
- Business rule validation through automated testing
- API contract testing for service boundaries
- End-to-end transaction flow testing

### Documentation Standards
- All business rules extracted and documented
- Transaction flows mapped to service operations
- Data structures preserved with cloud-native adaptations
- Migration strategy with risk mitigation plans

## Next Steps

1. **Service Implementation**: Use specifications to implement microservices
2. **API Development**: Implement RESTful APIs per contract specifications
3. **Data Migration**: Execute dual-write pattern for data consistency
4. **Integration Testing**: Validate service interactions and transaction flows
5. **Production Cutover**: Gradual migration using Strangler Fig pattern

This comprehensive specification ensures that the sophisticated financial transaction logic embedded in the NonStop TAL modules is fully preserved and properly architected for the cloud-native microservices implementation.