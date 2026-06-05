# ATM System Data Flow Diagrams

## Overview

This document presents the data flow patterns and service dependencies for the ATM microservices architecture. The diagrams show how data moves between services during typical ATM operations and identify critical vs. non-critical paths.

## Service Dependency Graph

```mermaid
graph TB
    subgraph "External Systems"
        HSM[Hardware Security Module]
        EMS[Event Management System]
        TMF[Transaction Monitoring Facility]
    end
    
    subgraph "ATM Microservices"
        HW[Hardware Interface Service]
        SESSION[Session Management Service]
        TXN[Transaction Processing Service]
        ACCOUNT[Account Management Service]
        AUDIT[Audit Service]
    end
    
    subgraph "Data Stores"
        ACCOUNTS[(Accounts Database)]
        AUDITLOG[(Audit Log Database)]
        SESSIONS[(Session Store)]
    end
    
    %% Service Dependencies
    HW --> SESSION
    HW --> ACCOUNT
    HW --> AUDIT
    SESSION --> TXN
    SESSION --> AUDIT
    TXN --> ACCOUNT
    TXN --> AUDIT
    
    %% External System Dependencies
    HW --> HSM
    AUDIT --> EMS
    SESSION --> TMF
    TXN --> TMF
    
    %% Data Store Dependencies
    ACCOUNT --> ACCOUNTS
    AUDIT --> AUDITLOG
    SESSION --> SESSIONS
    
    %% Styling
    classDef service fill:#e1f5fe
    classDef external fill:#fff3e0
    classDef datastore fill:#f3e5f5
    
    class HW,SESSION,TXN,ACCOUNT,AUDIT service
    class HSM,EMS,TMF external
    class ACCOUNTS,AUDITLOG,SESSIONS datastore
```

## Primary Transaction Flow

### Withdrawal Transaction Sequence

```mermaid
sequenceDiagram
    participant Customer
    participant HW as Hardware Service
    participant SESSION as Session Service
    participant TXN as Transaction Service
    participant ACCOUNT as Account Service
    participant AUDIT as Audit Service
    participant HSM
    participant TMF
    
    Customer->>HW: Insert Card
    HW->>ACCOUNT: Validate Account
    ACCOUNT-->>HW: Account Valid
    HW->>SESSION: Create Session
    SESSION-->>HW: Session Created
    
    Customer->>HW: Enter PIN
    HW->>HSM: Encrypt PIN
    HSM-->>HW: PIN Block
    HW->>TXN: Verify PIN
    TXN->>ACCOUNT: Check PIN
    ACCOUNT-->>TXN: PIN Valid
    TXN-->>HW: PIN Verified
    HW->>SESSION: Update State (Authenticated)
    
    Customer->>HW: Select Withdrawal
    HW->>SESSION: Update State (Transaction)
    Customer->>HW: Enter Amount
    HW->>SESSION: Set Pending Amount
    
    SESSION->>TMF: Begin Transaction
    TMF-->>SESSION: Transaction ID
    SESSION->>TXN: Process Withdrawal
    TXN->>ACCOUNT: Lock Account
    ACCOUNT-->>TXN: Account Locked
    TXN->>ACCOUNT: Check Balance
    ACCOUNT-->>TXN: Sufficient Funds
    TXN->>ACCOUNT: Update Balance
    ACCOUNT-->>TXN: Balance Updated
    TXN->>AUDIT: Log Transaction
    TXN-->>SESSION: Transaction Complete
    SESSION->>TMF: Commit Transaction
    TMF-->>SESSION: Committed
    
    SESSION->>HW: Dispense Cash
    HW->>Customer: Cash Dispensed
    SESSION->>HW: Eject Card
    HW->>Customer: Card Ejected
    SESSION->>AUDIT: Log Session End
```

### Transfer Transaction Sequence

```mermaid
sequenceDiagram
    participant SESSION as Session Service
    participant TXN as Transaction Service
    participant ACCOUNT as Account Service
    participant AUDIT as Audit Service
    participant TMF
    
    SESSION->>TMF: Begin Transaction
    TMF-->>SESSION: Transaction ID
    SESSION->>TXN: Process Transfer
    
    %% Lock both accounts
    TXN->>ACCOUNT: Lock Source Account
    ACCOUNT-->>TXN: Source Locked
    TXN->>ACCOUNT: Lock Destination Account
    ACCOUNT-->>TXN: Destination Locked
    
    %% Validate and update
    TXN->>ACCOUNT: Check Source Balance
    ACCOUNT-->>TXN: Sufficient Funds
    TXN->>ACCOUNT: Validate Destination
    ACCOUNT-->>TXN: Destination Valid
    
    %% Atomic update
    TXN->>ACCOUNT: Debit Source
    ACCOUNT-->>TXN: Source Updated
    TXN->>ACCOUNT: Credit Destination
    ACCOUNT-->>TXN: Destination Updated
    
    %% Audit both legs
    TXN->>AUDIT: Log Debit
    TXN->>AUDIT: Log Credit
    
    TXN-->>SESSION: Transfer Complete
    SESSION->>TMF: Commit Transaction
    TMF-->>SESSION: Committed
```

## Data Flow Patterns

### Synchronous Critical Path

```mermaid
flowchart LR
    subgraph "Critical Path (Synchronous)"
        A[Card Insert] --> B[Account Validation]
        B --> C[Session Creation]
        C --> D[PIN Verification]
        D --> E[Transaction Request]
        E --> F[Balance Check]
        F --> G[Account Update]
        G --> H[Transaction Commit]
    end
    
    subgraph "Non-Critical Path (Asynchronous)"
        I[Audit Logging]
        J[EMS Events]
        K[Compliance Reports]
    end
    
    G -.-> I
    H -.-> J
    I -.-> K
    
    classDef critical fill:#ffcdd2
    classDef noncritical fill:#c8e6c9
    
    class A,B,C,D,E,F,G,H critical
    class I,J,K noncritical
```

### Event-Driven Flows

```mermaid
flowchart TB
    subgraph "Event Publishers"
        HW[Hardware Service]
        SESSION[Session Service]
        TXN[Transaction Service]
        ACCOUNT[Account Service]
    end
    
    subgraph "Event Bus"
        EVENTS[Event Stream]
    end
    
    subgraph "Event Consumers"
        AUDIT[Audit Service]
        MONITOR[Monitoring Service]
        FRAUD[Fraud Detection]
        REPORT[Reporting Service]
    end
    
    HW --> EVENTS
    SESSION --> EVENTS
    TXN --> EVENTS
    ACCOUNT --> EVENTS
    
    EVENTS --> AUDIT
    EVENTS --> MONITOR
    EVENTS --> FRAUD
    EVENTS --> REPORT
    
    classDef publisher fill:#e3f2fd
    classDef consumer fill:#f1f8e9
    classDef eventbus fill:#fff8e1
    
    class HW,SESSION,TXN,ACCOUNT publisher
    class AUDIT,MONITOR,FRAUD,REPORT consumer
    class EVENTS eventbus
```

## Service Communication Patterns

### Request-Response (Synchronous)

| From Service | To Service | Data Type | Trigger | SLA |
|-------------|------------|-----------|---------|-----|
| Hardware | Session | Card Data | Card Insert | 100ms |
| Session | Transaction | Transaction Request | User Action | 200ms |
| Transaction | Account | Balance Check | Transaction Start | 50ms |
| Transaction | Account | Balance Update | Transaction Process | 100ms |
| Hardware | Account | PIN Verification | PIN Entry | 150ms |

### Event Publishing (Asynchronous)

| Publisher | Event Type | Consumers | Delivery Guarantee |
|-----------|------------|-----------|-------------------|
| Transaction | Transaction Completed | Audit, Monitoring | At-least-once |
| Session | Session Started/Ended | Audit, Fraud Detection | At-least-once |
| Account | Account Locked | Audit, Monitoring, Fraud | At-least-once |
| Hardware | Security Event | Audit, Security | At-least-once |

### Circuit Breaker Configuration

```mermaid
graph LR
    subgraph "Circuit Breaker Patterns"
        A[Session → Transaction]
        B[Transaction → Account]
        C[Hardware → Session]
        D[Any → Audit]
    end
    
    A --> A1[Timeout: 5s<br/>Failure Threshold: 5<br/>Recovery Time: 30s]
    B --> B1[Timeout: 2s<br/>Failure Threshold: 3<br/>Recovery Time: 10s]
    C --> C1[Timeout: 3s<br/>Failure Threshold: 5<br/>Recovery Time: 60s]
    D --> D1[Timeout: 10s<br/>Failure Threshold: 10<br/>Recovery Time: 5s]
```

## Data Consistency Patterns

### Strong Consistency (ACID)

```mermaid
flowchart TD
    subgraph "ACID Transaction Boundary"
        START[Begin Transaction]
        LOCK[Lock Resources]
        VALIDATE[Validate Business Rules]
        UPDATE[Update Data]
        COMMIT[Commit Transaction]
    end
    
    START --> LOCK
    LOCK --> VALIDATE
    VALIDATE --> UPDATE
    UPDATE --> COMMIT
    
    VALIDATE -->|Validation Fails| ABORT[Abort Transaction]
    UPDATE -->|Update Fails| ABORT
    COMMIT -->|Commit Fails| ABORT
    
    classDef success fill:#c8e6c9
    classDef failure fill:#ffcdd2
    
    class START,LOCK,VALIDATE,UPDATE,COMMIT success
    class ABORT failure
```

### Eventual Consistency (Audit Trail)

```mermaid
flowchart LR
    subgraph "Transaction Processing"
        TXN[Transaction Committed]
    end
    
    subgraph "Audit Pipeline"
        QUEUE[Event Queue]
        PROCESS[Audit Processor]
        STORE[Audit Store]
        INDEX[Search Index]
    end
    
    TXN --> QUEUE
    QUEUE --> PROCESS
    PROCESS --> STORE
    PROCESS --> INDEX
    
    QUEUE -.->|Retry on Failure| PROCESS
    PROCESS -.->|Eventual Consistency| STORE
    
    classDef immediate fill:#ffcdd2
    classDef eventual fill:#fff3e0
    
    class TXN immediate
    class QUEUE,PROCESS,STORE,INDEX eventual
```

## Error Handling and Compensation

### Saga Pattern for Distributed Transactions

```mermaid
sequenceDiagram
    participant Orchestrator
    participant Account
    participant Audit
    participant Hardware
    
    Note over Orchestrator: Transfer Transaction Saga
    
    Orchestrator->>Account: Debit Source Account
    Account-->>Orchestrator: Success
    
    Orchestrator->>Account: Credit Destination Account
    Account-->>Orchestrator: Failure
    
    Note over Orchestrator: Compensation Required
    
    Orchestrator->>Account: Compensate: Credit Source Account
    Account-->>Orchestrator: Compensated
    
    Orchestrator->>Audit: Log Compensation
    Audit-->>Orchestrator: Logged
    
    Orchestrator->>Hardware: Display Error Message
```

### Retry Patterns

```mermaid
flowchart TD
    START[Service Call]
    CALL[Execute Request]
    SUCCESS{Success?}
    RETRY_CHECK{Retries < Max?}
    BACKOFF[Exponential Backoff]
    CIRCUIT{Circuit Open?}
    FALLBACK[Execute Fallback]
    END_SUCCESS[Return Success]
    END_FAILURE[Return Failure]
    
    START --> CALL
    CALL --> SUCCESS
    SUCCESS -->|Yes| END_SUCCESS
    SUCCESS -->|No| CIRCUIT
    CIRCUIT -->|No| RETRY_CHECK
    CIRCUIT -->|Yes| FALLBACK
    RETRY_CHECK -->|Yes| BACKOFF
    RETRY_CHECK -->|No| END_FAILURE
    BACKOFF --> CALL
    FALLBACK --> END_FAILURE
    
    classDef success fill:#c8e6c9
    classDef failure fill:#ffcdd2
    classDef decision fill:#fff3e0
    
    class START,CALL,BACKOFF,END_SUCCESS success
    class END_FAILURE,FALLBACK failure
    class SUCCESS,RETRY_CHECK,CIRCUIT decision
```

## Performance and Scalability Considerations

### Service Scaling Patterns

| Service | Scaling Strategy | Partition Key | Bottleneck |
|---------|------------------|---------------|------------|
| Account Management | Horizontal | Account ID Hash | Database I/O |
| Transaction Processing | Horizontal | Session ID | Business Logic CPU |
| Session Management | Horizontal | Terminal ID | Memory (State) |
| Hardware Interface | Vertical | Terminal ID | Hardware I/O |
| Audit Service | Horizontal | Time Window | Write Throughput |

### Caching Strategy

```mermaid
flowchart LR
    subgraph "Cache Layers"
        L1[L1: Service Cache]
        L2[L2: Distributed Cache]
        L3[L3: Database]
    end
    
    REQUEST[Service Request]
    
    REQUEST --> L1
    L1 -->|Miss| L2
    L2 -->|Miss| L3
    L3 --> L2
    L2 --> L1
    L1 --> RESPONSE[Response]
    
    classDef cache fill:#e1f5fe
    classDef database fill:#f3e5f5
    
    class L1,L2 cache
    class L3 database
```

## Monitoring and Observability

### Distributed Tracing

```mermaid
flowchart LR
    subgraph "Trace Span Hierarchy"
        ROOT[ATM Transaction]
        SESSION_SPAN[Session Management]
        TXN_SPAN[Transaction Processing]
        ACCOUNT_SPAN[Account Update]
        AUDIT_SPAN[Audit Logging]
    end
    
    ROOT --> SESSION_SPAN
    SESSION_SPAN --> TXN_SPAN
    TXN_SPAN --> ACCOUNT_SPAN
    TXN_SPAN --> AUDIT_SPAN
    
    classDef span fill:#e8f5e8
    class ROOT,SESSION_SPAN,TXN_SPAN,ACCOUNT_SPAN,AUDIT_SPAN span
```

### Key Metrics

| Metric Type | Service | Metric Name | Threshold |
|-------------|---------|-------------|-----------|
| Latency | All | Response Time | p95 < 500ms |
| Throughput | Transaction | TPS | > 100 TPS |
| Error Rate | All | Error Percentage | < 0.1% |
| Availability | All | Uptime | > 99.9% |
| Business | Transaction | Success Rate | > 99.5% |

This data flow analysis provides the foundation for implementing the microservices architecture while maintaining the reliability and performance requirements of the ATM system.