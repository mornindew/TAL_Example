# Cloud SQL Migration Strategy for ATM Transaction Processing System

## Overview

This document outlines the comprehensive migration strategy from NonStop Enscribe hierarchical database to Google Cloud SQL relational database for the ATM Transaction Processing System. The migration preserves ACID properties, data integrity, and transaction semantics while modernizing the data persistence layer.

## Migration Architecture

### Source System: NonStop Enscribe
- **Platform**: HPE NonStop fault-tolerant system
- **Database**: Enscribe key-sequenced files
- **Transaction Management**: TMF (Transaction Management Facility)
- **Data Format**: Binary record structures with FIXED(2) monetary fields
- **Concurrency**: Record-level locking with automatic deadlock detection

### Target System: Google Cloud SQL
- **Platform**: Google Cloud Platform managed MySQL
- **Database**: Relational tables with proper normalization
- **Transaction Management**: InnoDB with configurable isolation levels
- **Data Format**: Standard SQL data types with DECIMAL precision
- **Concurrency**: Row-level locking with deadlock detection and retry logic

## Schema Mapping

### 1. Accounts Data (account_rec → accounts table)

| Enscribe Field | Type | Cloud SQL Field | Type | Conversion Notes |
|---|---|---|---|---|
| acct_id | STRING[8] | account_id | VARCHAR(8) PRIMARY KEY | Trim spaces, validate format |
| holder_name | STRING[30] | holder_name | VARCHAR(30) NOT NULL | Trim trailing spaces |
| acct_type | STRING[10] | account_type | VARCHAR(10) CHECK | Validate against enum values |
| balance | FIXED(2) | balance | DECIMAL(12,2) | Divide by 100 (cents → dollars) |
| available_bal | FIXED(2) | available_balance | DECIMAL(12,2) | Divide by 100 (cents → dollars) |
| pin_block | STRING[8] | pin_hash | VARCHAR(64) | Convert to secure hash (bcrypt/scrypt) |
| pin_attempts | INT | pin_attempts | INTEGER CHECK | Range validation (0-3) |
| acct_status | INT | account_status | INTEGER CHECK | Enum validation (0-3) |
| acct_flags | INT | account_flags | INTEGER | Preserve bit field values |
| - | - | created_at | TIMESTAMP | New audit field |
| - | - | updated_at | TIMESTAMP | New audit field |

### 2. Audit Log (audit_rec → audit_log table)

| Enscribe Field | Type | Cloud SQL Field | Type | Conversion Notes |
|---|---|---|---|---|
| julian_ts + seq_num | Composite Key | audit_id | BIGINT AUTO_INCREMENT | New surrogate primary key |
| julian_ts | INT(4) | transaction_timestamp | TIMESTAMP(6) | Convert from Julian to SQL timestamp |
| seq_num | INT | sequence_number | INTEGER | Preserve for uniqueness |
| txn_type | INT | transaction_type | INTEGER CHECK | Validate against reference table |
| src_acct_id | STRING[8] | source_account_id | VARCHAR(8) FK | Foreign key to accounts |
| dst_acct_id | STRING[8] | destination_account_id | VARCHAR(8) FK | Nullable, foreign key to accounts |
| txn_amount | FIXED(2) | transaction_amount | DECIMAL(12,2) | Divide by 100 (cents → dollars) |
| balance_after | FIXED(2) | balance_after | DECIMAL(12,2) | Divide by 100 (cents → dollars) |
| txn_status | INT | transaction_status | INTEGER | Preserve status codes |
| terminal_id | INT | terminal_id | INTEGER | Preserve terminal identification |
| node_number | INT | node_number | INTEGER | Preserve node information |

### 3. Sessions (session_rec → sessions table)

| Enscribe Field | Type | Cloud SQL Field | Type | Conversion Notes |
|---|---|---|---|---|
| - | - | session_id | VARCHAR(36) PRIMARY KEY | New UUID primary key |
| acct_id | STRING[8] | account_id | VARCHAR(8) FK | Foreign key to accounts |
| session_state | INT | session_state | INTEGER CHECK | Validate state range (0-8) |
| pin_attempts | INT | pin_attempts | INTEGER CHECK | Range validation (0-3) |
| pending_amount | FIXED(2) | pending_amount | DECIMAL(12,2) | Divide by 100 (cents → dollars) |
| xfer_dest | STRING[8] | transfer_destination | VARCHAR(8) FK | Foreign key to accounts |
| session_start_ts | INT(4) | session_start_time | TIMESTAMP | Convert from Julian timestamp |
| terminal_id | INT | terminal_id | INTEGER | Preserve terminal identification |
| session_flags | INT | session_flags | INTEGER | Preserve bit field values |
| - | - | created_at | TIMESTAMP | New audit field |
| - | - | updated_at | TIMESTAMP | New audit field |

## Data Migration Process

### Phase 1: Pre-Migration Setup
1. **Environment Preparation**
   - Provision Cloud SQL instance with appropriate sizing
   - Configure VPC networking and security groups
   - Set up database users and permissions
   - Enable binary logging for point-in-time recovery

2. **Schema Creation**
   ```sql
   -- Execute cloud_sql_schema.sql
   -- Creates tables, indexes, constraints, and reference data
   -- Sets up stored procedures and functions
   ```

3. **Migration Infrastructure**
   - Create staging tables for data validation
   - Set up migration logging and monitoring
   - Prepare data extraction utilities

### Phase 2: Data Extraction
1. **Enscribe Data Export**
   ```tal
   -- Use TAL/COBOL utilities to extract binary records
   -- Convert to delimited text format
   -- Validate data integrity during extraction
   ```

2. **Data Transformation**
   - Convert FIXED(2) monetary values (cents → dollars)
   - Transform JULIANTIMESTAMP to SQL TIMESTAMP
   - Trim space-padded strings
   - Convert PIN blocks to secure hashes
   - Generate UUIDs for new primary keys

### Phase 3: Data Loading
1. **Staging Load**
   ```sql
   -- Load data into staging tables
   LOAD DATA INFILE 'accounts_export.csv' 
   INTO TABLE migration_accounts_staging;
   ```

2. **Data Validation**
   ```sql
   -- Execute validation procedures
   CALL validate_staged_accounts();
   CALL validate_staged_audit();
   ```

3. **Production Load**
   ```sql
   -- Migrate validated data to production tables
   CALL migrate_accounts();
   CALL migrate_audit_log();
   ```

### Phase 4: Verification
1. **Data Integrity Checks**
   ```sql
   -- Verify record counts match
   -- Validate monetary totals
   -- Check referential integrity
   CALL verify_migration_integrity();
   ```

2. **Performance Testing**
   - Execute representative queries
   - Validate transaction throughput
   - Test concurrent access patterns

## Transaction Isolation Configuration

### ACID Properties Mapping

| NonStop TMF | Cloud SQL InnoDB | Configuration |
|---|---|---|
| Automatic transaction management | Manual transaction control | `SET autocommit = 0` |
| Record-level locking | Row-level locking | InnoDB default |
| Deadlock detection | Deadlock detection | `innodb_deadlock_detect = ON` |
| Automatic rollback on failure | Manual rollback handling | Exception handling in procedures |
| Durable commits | Durable commits | `innodb_flush_log_at_trx_commit = 1` |

### Isolation Level Strategy

| Operation Type | Isolation Level | Rationale |
|---|---|---|
| Balance Inquiry | READ COMMITTED | Allows concurrent reads, prevents dirty reads |
| Monetary Transactions | SERIALIZABLE | Maximum consistency for financial operations |
| Session Management | REPEATABLE READ | Consistent session state during operations |
| Audit Logging | READ COMMITTED | Append-only operations, minimal locking |

### Transaction Management Procedures

```sql
-- Begin ATM transaction with appropriate isolation
CALL begin_atm_transaction('WITHDRAWAL', 'ACC-1004', @txn_id, @status);

-- Execute business logic with deadlock retry
CALL execute_with_deadlock_retry('WITHDRAWAL', 'ACC-1004', 100.00, 1001, 3, @status);

-- Commit with audit logging
CALL commit_atm_transaction(@txn_id, 'WITHDRAWAL', 'ACC-1004', 100.00, 1001, @status);
```

## Security Considerations

### PIN Security Migration
- **Source**: 8-byte ISO-0 PIN blocks (HSM-encrypted)
- **Target**: Secure hash storage (bcrypt/scrypt with salt)
- **Migration**: Re-hash during migration, require PIN reset for users

### Data Encryption
- **At Rest**: Cloud SQL automatic encryption
- **In Transit**: SSL/TLS connections required
- **Application**: Encrypt sensitive fields at application layer

### Access Control
- **Database Users**: Principle of least privilege
- **Network Security**: VPC private networking
- **Audit Logging**: Enable Cloud SQL audit logs

## Performance Optimization

### Indexing Strategy
```sql
-- Primary access patterns
CREATE INDEX idx_accounts_holder_name ON accounts(holder_name);
CREATE INDEX idx_audit_timestamp ON audit_log(transaction_timestamp);
CREATE INDEX idx_audit_source_acct ON audit_log(source_account_id);
CREATE INDEX idx_sessions_terminal ON sessions(terminal_id);
```

### Connection Pooling
- Configure connection pool size based on concurrent ATM terminals
- Use prepared statements for frequently executed queries
- Implement connection retry logic for transient failures

### Query Optimization
- Use EXPLAIN to analyze query execution plans
- Optimize JOIN operations with proper indexing
- Consider partitioning for large audit tables

## Monitoring and Maintenance

### Migration Monitoring
```sql
-- Monitor migration progress
SELECT * FROM migration_status_report 
WHERE migration_phase = 'FULL_MIGRATION';

-- Check for errors
SELECT * FROM migration_log 
WHERE status = 'FAILED' 
ORDER BY start_time DESC;
```

### Production Monitoring
- **Performance**: Query response times, throughput metrics
- **Availability**: Connection pool health, deadlock frequency
- **Data Integrity**: Balance reconciliation, audit trail completeness

### Backup and Recovery
- **Automated Backups**: Daily full backups with point-in-time recovery
- **Cross-Region Replication**: For disaster recovery
- **Backup Testing**: Regular restore testing procedures

## Rollback Strategy

### Migration Rollback
1. **Data Rollback**: Restore from pre-migration backup
2. **Application Rollback**: Switch connection strings back to Enscribe
3. **Verification**: Validate system functionality

### Emergency Procedures
- **Immediate Rollback**: Automated scripts for rapid rollback
- **Data Synchronization**: Procedures to sync any post-migration changes
- **Communication Plan**: Stakeholder notification procedures

## Testing Strategy

### Unit Tests
- Schema validation tests
- Data conversion function tests
- Constraint enforcement tests

### Integration Tests
- End-to-end transaction processing
- Concurrent access testing
- Failover scenario testing

### Performance Tests
- Load testing with realistic transaction volumes
- Stress testing for peak usage scenarios
- Endurance testing for long-running operations

## Success Criteria

### Functional Requirements
- ✅ All Enscribe data successfully migrated
- ✅ Data integrity maintained (checksums, totals)
- ✅ All business rules enforced via constraints
- ✅ Transaction semantics preserved

### Non-Functional Requirements
- ✅ Query response time < 100ms for balance inquiries
- ✅ Transaction throughput ≥ current system capacity
- ✅ 99.9% availability during business hours
- ✅ Zero data loss during migration

### Compliance Requirements
- ✅ PCI DSS compliance for payment card data
- ✅ SOX compliance for financial reporting
- ✅ Audit trail completeness and immutability
- ✅ Data retention policy enforcement

## Implementation Timeline

| Phase | Duration | Key Activities |
|---|---|---|
| Phase 1: Setup | 2 weeks | Environment provisioning, schema creation |
| Phase 2: Development | 4 weeks | Migration scripts, testing procedures |
| Phase 3: Testing | 3 weeks | Unit, integration, performance testing |
| Phase 4: Migration | 1 week | Data migration execution |
| Phase 5: Validation | 1 week | Post-migration verification |
| **Total** | **11 weeks** | **Complete migration project** |

## Risk Mitigation

| Risk | Impact | Probability | Mitigation |
|---|---|---|---|
| Data corruption during migration | High | Low | Comprehensive testing, checksums, rollback procedures |
| Performance degradation | Medium | Medium | Load testing, query optimization, capacity planning |
| Extended downtime | High | Low | Parallel migration, quick rollback procedures |
| Security vulnerabilities | High | Low | Security review, penetration testing, compliance audit |

## Conclusion

This migration strategy provides a comprehensive approach to modernizing the ATM system's data persistence layer while maintaining the reliability, consistency, and performance characteristics of the original NonStop Enscribe system. The phased approach minimizes risk while ensuring business continuity throughout the migration process.

The combination of proper schema design, transaction isolation configuration, and comprehensive testing ensures that the migrated system will meet all functional and non-functional requirements while providing a foundation for future enhancements and scalability.