# ATM Microservices Implementation Example

This directory contains a complete implementation example of the Authentication Service microservice, demonstrating how the TAL monolith has been decomposed into modern cloud-native microservices.

## Architecture Overview

The implementation shows the transformation from the original TAL modules:

- **CARDPIN.TAL** → Authentication Service (card validation, PIN verification)
- **SESSION.TAL** → Authentication Service (session management)
- **TRANSACT.TAL** → Transaction Service (financial operations)
- **DBACCESS.TAL** → Account Service (data access)
- **LOGGER.TAL** → Audit Service (logging and compliance)

## Authentication Service Implementation

### Key Features

1. **Card Processing**: Validates card insertion and initiates sessions
2. **PIN Verification**: Integrates with HSM for secure PIN validation
3. **Session Management**: Maintains session state with timeout handling
4. **Event Publishing**: Publishes domain events to Kafka for audit trail
5. **Security**: JWT tokens, mTLS, and encrypted communication

### Technology Stack

- **Framework**: Spring Boot 3.1.5 with Spring Cloud
- **Database**: PostgreSQL with JPA/Hibernate
- **Messaging**: Apache Kafka for event streaming
- **Security**: Spring Security with JWT
- **Monitoring**: Micrometer with Prometheus metrics
- **Documentation**: OpenAPI 3.0 with Swagger UI

### API Endpoints

```
POST /auth/card-insert    - Process card insertion
POST /auth/pin-verify     - Verify PIN entry
POST /auth/session-end    - End ATM session
GET  /auth/actuator/health - Health check
```

## Running the Example

### Prerequisites

- Docker and Docker Compose
- Java 17+ (for local development)
- Maven 3.8+ (for building)

### Quick Start

1. **Start Infrastructure**:
   ```bash
   docker-compose up -d kafka postgres redis
   ```

2. **Build and Run Authentication Service**:
   ```bash
   cd authentication-service
   mvn clean package
   docker build -t atm/authentication-service .
   docker-compose up auth-service
   ```

3. **Access Services**:
   - API Documentation: http://localhost:8081/auth/swagger-ui.html
   - Health Check: http://localhost:8081/auth/actuator/health
   - Metrics: http://localhost:8081/auth/actuator/prometheus

### Full Environment

To run all microservices:

```bash
docker-compose up -d
```

This starts:
- All 4 microservices (auth, account, transaction, audit)
- PostgreSQL databases for each service
- Kafka for event streaming
- Redis for session caching
- Prometheus and Grafana for monitoring
- API Gateway (Nginx) for routing

## Testing the Implementation

### Unit Tests

```bash
cd authentication-service
mvn test
```

### Integration Tests

```bash
mvn test -Dtest=AuthenticationServiceIntegrationTest
```

### API Testing

Use the provided Postman collection or curl commands:

```bash
# Card insertion
curl -X POST http://localhost:8081/auth/card-insert \
  -H "Content-Type: application/json" \
  -d '{
    "accountId": "ACC-1004",
    "terminalId": 12345,
    "cardType": "MAGNETIC"
  }'

# PIN verification
curl -X POST http://localhost:8081/auth/pin-verify \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "session-uuid",
    "encryptedPin": "encrypted-pin-block"
  }'
```

## Business Logic Preservation

The implementation maintains all business rules from the original TAL system:

### Session States
- `IDLE` → `CARD_READ` → `PIN_ENTRY` → `AUTHED` → `SESSION_END`

### Security Rules
- Maximum 3 PIN attempts before account lockout
- Session timeout after 5 minutes of inactivity
- HSM integration for PIN verification (no plaintext PIN handling)

### Audit Trail
- All authentication events published to Kafka
- Comprehensive logging for compliance
- Event correlation with unique IDs

## Monitoring and Observability

### Metrics
- Business metrics: Authentication success/failure rates
- Technical metrics: Response times, error rates, throughput
- Custom metrics: PIN failure patterns, session durations

### Logging
- Structured JSON logging with correlation IDs
- Centralized log aggregation ready
- Security event monitoring

### Health Checks
- Database connectivity
- Kafka connectivity
- HSM availability
- Memory and CPU usage

## Security Implementation

### Authentication
- JWT tokens for service-to-service communication
- Session-based authentication for ATM operations
- HSM integration for PIN verification

### Data Protection
- Encrypted communication (TLS)
- Sensitive data encryption at rest
- PCI DSS compliance patterns

### Network Security
- Service mesh ready (Istio)
- Network policies for Kubernetes
- API rate limiting

## Migration from TAL

The implementation demonstrates the migration strategy:

1. **API Gateway**: Routes requests to appropriate services
2. **Event-Driven**: Replaces TAL audit logging with Kafka events
3. **Database Per Service**: Each service owns its data
4. **Circuit Breakers**: Resilience patterns for service failures
5. **Observability**: Modern monitoring and alerting

## Next Steps

1. **Complete Implementation**: Build remaining services (account, transaction, audit)
2. **Service Mesh**: Deploy with Istio for advanced traffic management
3. **Kubernetes**: Deploy to Kubernetes with proper scaling
4. **CI/CD Pipeline**: Implement automated testing and deployment
5. **Performance Testing**: Load testing and optimization
6. **Security Hardening**: Penetration testing and security audit

## Files Structure

```
authentication-service/
├── src/main/java/com/atm/auth/
│   ├── AuthenticationServiceApplication.java
│   ├── controller/AuthenticationController.java
│   ├── service/AuthenticationService.java
│   ├── entity/Session.java
│   ├── client/HsmClient.java
│   ├── event/EventPublisher.java
│   └── dto/...
├── src/main/resources/
│   └── application.yml
├── pom.xml
└── Dockerfile

docker-compose.yml
monitoring/
├── prometheus.yml
└── grafana/
gateway/
└── nginx.conf
```

This implementation serves as a blueprint for modernizing the entire TAL ATM system into cloud-native microservices while preserving all business logic and security requirements.