# Observability Requirements

## Overview

This document defines the observability requirements for migrating the NonStop ATM Transaction Processing System from EMS (Event Management System) logging to cloud-native monitoring, logging, and tracing suitable for Kubernetes deployment.

The current system uses NonStop EMS for event logging, which cannot integrate with modern cloud monitoring stacks. This migration establishes structured JSON logging, Prometheus metrics, and distributed tracing to enable comprehensive observability in cloud environments.

## Structured Logging

### Requirements

The system must replace EMS event logging with structured JSON logging that provides:

- **Format**: JSON-structured log entries with consistent schema
- **Levels**: INFO, WARN, ERROR severity levels matching EMS severity codes
- **Context**: Rich contextual information including trace IDs, session IDs, and business context
- **Performance**: Asynchronous logging to avoid blocking transaction processing
- **Compliance**: Audit trail requirements for financial transactions

### Log Levels

| Level | Description | EMS Equivalent |
|-------|-------------|----------------|
| INFO  | Normal operations, transaction events | EMS_SEV_INFO (0) |
| WARN  | Warning conditions, security events | EMS_SEV_WARN (4) |
| ERROR | Error conditions, system failures | EMS_SEV_ERROR (8) |

### JSON Schema

All log entries must follow this base schema:

```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "level": "INFO",
  "service": "atm-transaction-service",
  "version": "4.2.0",
  "node_id": "node-1",
  "trace_id": "abc123def456",
  "span_id": "789ghi012jkl",
  "session_id": "sess_789012345",
  "event_type": "transaction.commit",
  "message": "Transaction committed successfully",
  "context": {
    "account_id": "ACC-1004",
    "transaction_type": "withdrawal",
    "amount": 100.00,
    "balance_after": 4720.00,
    "terminal_id": "ATM001"
  }
}
```

## EMS Event Mapping

The following table maps existing EMS events to structured log events:

| EMS Event | EMS Code | New Event Type | Level | Description |
|-----------|----------|----------------|-------|-------------|
| EMS_ATM_INFO | 1000 | system.info | INFO | General information |
| EMS_ATM_WARN | 1001 | system.warning | WARN | System warnings |
| EMS_ATM_ERROR | 1002 | system.error | ERROR | System errors |
| EMS_TXN_COMMIT | 1010 | transaction.commit | INFO | Transaction committed |
| EMS_TXN_ABORT | 1011 | transaction.abort | WARN | Transaction aborted |
| EMS_PIN_FAIL | 1020 | security.pin_failure | WARN | PIN verification failed |
| EMS_ACCT_LOCK | 1021 | security.account_locked | ERROR | Account locked |
| EMS_SESSION_START | 1030 | session.start | INFO | Session started |
| EMS_SESSION_END | 1031 | session.end | INFO | Session ended |

### Transaction Event Examples

**Transaction Commit Event:**
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "level": "INFO",
  "service": "atm-transaction-service",
  "event_type": "transaction.commit",
  "message": "Transaction committed successfully",
  "context": {
    "transaction_id": "txn_abc123",
    "account_id": "ACC-1004",
    "transaction_type": "withdrawal",
    "amount": 100.00,
    "balance_before": 4820.00,
    "balance_after": 4720.00,
    "terminal_id": "ATM001",
    "tmf_tag": 12345
  }
}
```

**Security Event Example:**
```json
{
  "timestamp": "2024-01-15T10:31:15.456Z",
  "level": "WARN",
  "service": "atm-transaction-service",
  "event_type": "security.pin_failure",
  "message": "PIN verification failed",
  "context": {
    "account_id": "ACC-1004",
    "attempt_number": 2,
    "terminal_id": "ATM001",
    "session_id": "sess_789012345",
    "remaining_attempts": 1
  }
}
```

## Metrics

### Requirements

The system must expose Prometheus-compatible metrics via HTTP endpoints for monitoring business and technical metrics.

### Endpoints

- **Metrics Endpoint**: `/metrics` - Prometheus format metrics
- **Port**: 8080 (configurable via environment variable)
- **Format**: Prometheus text exposition format

### Business Metrics

| Metric Name | Type | Description | Labels |
|-------------|------|-------------|--------|
| `atm_transactions_total` | Counter | Total transactions processed | `type`, `status`, `terminal_id` |
| `atm_transaction_amount_total` | Counter | Total transaction amount | `type`, `terminal_id` |
| `atm_transaction_duration_seconds` | Histogram | Transaction processing time | `type`, `terminal_id` |
| `atm_account_balance_total` | Gauge | Current account balances | `account_type` |
| `atm_sessions_active` | Gauge | Active ATM sessions | `terminal_id` |
| `atm_pin_failures_total` | Counter | PIN verification failures | `terminal_id` |
| `atm_accounts_locked_total` | Counter | Accounts locked due to PIN failures | `terminal_id` |

### Technical Metrics

| Metric Name | Type | Description | Labels |
|-------------|------|-------------|--------|
| `atm_database_operations_total` | Counter | Database operations | `operation`, `status` |
| `atm_database_connection_pool_size` | Gauge | Database connection pool size | `pool_name` |
| `atm_tmf_transactions_total` | Counter | TMF transactions | `status` |
| `atm_memory_usage_bytes` | Gauge | Memory usage | `type` |
| `atm_cpu_usage_percent` | Gauge | CPU usage percentage | |

## Health Checks

### Requirements

The system must provide health check endpoints for Kubernetes liveness and readiness probes.

### Endpoints

#### Liveness Probe
- **Endpoint**: `/health/live`
- **Method**: GET
- **Port**: 8080
- **Response**: HTTP 200 OK if service is alive
- **Checks**: Basic service responsiveness

#### Readiness Probe
- **Endpoint**: `/health/ready`
- **Method**: GET  
- **Port**: 8080
- **Response**: HTTP 200 OK if service is ready to accept traffic
- **Checks**: 
  - Database connectivity
  - TMF subsystem availability
  - EMS connection (during migration)
  - Memory/CPU thresholds

### Response Format

```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:45.123Z",
  "version": "4.2.0",
  "checks": {
    "database": {
      "status": "healthy",
      "response_time_ms": 15
    },
    "tmf": {
      "status": "healthy",
      "active_transactions": 3
    },
    "memory": {
      "status": "healthy",
      "usage_percent": 65
    }
  }
}
```

### Kubernetes Integration

```yaml
apiVersion: v1
kind: Pod
spec:
  containers:
  - name: atm-service
    livenessProbe:
      httpGet:
        path: /health/live
        port: 8080
      initialDelaySeconds: 30
      periodSeconds: 10
    readinessProbe:
      httpGet:
        path: /health/ready
        port: 8080
      initialDelaySeconds: 5
      periodSeconds: 5
```

## Distributed Tracing

### Requirements

The system must implement distributed tracing using OpenTelemetry to track requests across service boundaries and provide end-to-end transaction visibility.

### Tracing System

- **Standard**: OpenTelemetry
- **Exporters**: Jaeger, Zipkin (configurable)
- **Sampling**: Configurable sampling rate (default 10%)
- **Context Propagation**: W3C Trace Context headers

### Trace Structure

#### Root Span
- **Name**: `atm.transaction`
- **Attributes**:
  - `atm.terminal_id`
  - `atm.account_id`
  - `atm.transaction_type`
  - `atm.session_id`

#### Child Spans
- `atm.database.read` - Database read operations
- `atm.database.write` - Database write operations
- `atm.tmf.begin` - TMF transaction begin
- `atm.tmf.commit` - TMF transaction commit
- `atm.pin.verify` - PIN verification
- `atm.balance.check` - Balance verification

### Trace Context

All log entries must include trace context:
- `trace_id`: Unique identifier for the entire trace
- `span_id`: Unique identifier for the current span
- `parent_span_id`: Parent span identifier (if applicable)

## Kubernetes Deployment Considerations

### Configuration Management

- **ConfigMaps**: Store observability configuration
- **Secrets**: Store sensitive configuration (API keys, certificates)
- **Environment Variables**: Runtime configuration overrides

### Service Discovery

- **Service Mesh**: Istio integration for automatic trace propagation
- **DNS**: Kubernetes DNS for service discovery
- **Load Balancing**: Kubernetes Service load balancing

### Resource Requirements

```yaml
resources:
  requests:
    memory: "512Mi"
    cpu: "250m"
  limits:
    memory: "1Gi"
    cpu: "500m"
```

### Monitoring Stack Integration

- **Prometheus**: Metrics collection and alerting
- **Grafana**: Dashboards and visualization
- **Jaeger**: Distributed tracing
- **Elasticsearch/Fluentd**: Log aggregation and search

### Security Considerations

- **RBAC**: Kubernetes role-based access control
- **Network Policies**: Restrict network access
- **Pod Security Standards**: Enforce security policies
- **Secrets Management**: Secure credential storage

## Migration Strategy

### Phase 1: Parallel Logging
- Implement structured logging alongside EMS
- Validate log format and content
- Test observability stack integration

### Phase 2: Metrics and Health Checks
- Implement Prometheus metrics endpoints
- Add health check endpoints
- Deploy monitoring infrastructure

### Phase 3: Distributed Tracing
- Implement OpenTelemetry tracing
- Add trace context to logs
- Validate end-to-end tracing

### Phase 4: EMS Deprecation
- Gradually reduce EMS logging
- Monitor for any missing observability
- Complete EMS removal

## Compliance and Audit Requirements

### Financial Regulations
- **Audit Trail**: Maintain complete transaction audit trail
- **Data Retention**: Configurable retention periods
- **Immutability**: Tamper-evident logging
- **Encryption**: Encrypt sensitive data in logs

### Performance Requirements
- **Latency**: < 1ms additional latency for logging
- **Throughput**: Support 10,000+ transactions per second
- **Storage**: Efficient log storage and rotation
- **Network**: Minimal network overhead for telemetry

This observability framework provides comprehensive monitoring, logging, and tracing capabilities while maintaining the reliability and performance requirements of the ATM transaction processing system.