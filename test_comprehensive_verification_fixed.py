#!/usr/bin/env python3
"""
Fixed comprehensive verification test for microservices architecture acceptance criteria.
"""

import pytest
import json
import yaml
import os
from pathlib import Path


class TestComprehensiveVerificationFixed:
    """Comprehensive tests for all acceptance criteria - fixed version."""
    
    def test_openapi_specifications_quality(self):
        """Test that all OpenAPI specifications are complete and high-quality."""
        api_files = [
            'api/account-service.yaml',
            'api/transaction-service.yaml', 
            'api/session-service.yaml',
            'api/audit-service.yaml'
        ]
        
        for api_file in api_files:
            with open(api_file, 'r') as f:
                spec = yaml.safe_load(f)
            
            # Verify OpenAPI 3.0.3 compliance
            assert spec['openapi'] == '3.0.3', f"{api_file} should use OpenAPI 3.0.3"
            
            # Verify required metadata
            assert 'info' in spec
            assert 'title' in spec['info']
            assert 'description' in spec['info']
            assert 'version' in spec['info']
            assert 'contact' in spec['info']
            
            # Verify servers configuration
            assert 'servers' in spec
            assert len(spec['servers']) >= 2  # dev and prod
            
            # Verify paths exist and have operations
            assert 'paths' in spec
            assert len(spec['paths']) > 0
            
            # Verify each path has proper HTTP methods
            for path, operations in spec['paths'].items():
                assert len(operations) > 0, f"Path {path} should have operations"
                for method, operation in operations.items():
                    if method in ['get', 'post', 'put', 'delete', 'patch']:
                        assert 'summary' in operation
                        assert 'description' in operation
                        assert 'operationId' in operation
                        assert 'responses' in operation
                        
                        # Verify response codes
                        assert '200' in operation['responses'] or '201' in operation['responses']
                        
            # Verify components and schemas
            assert 'components' in spec
            assert 'schemas' in spec['components']
            assert len(spec['components']['schemas']) > 0
            
            # Verify security schemes
            assert 'securitySchemes' in spec['components']
            assert 'BearerAuth' in spec['components']['securitySchemes']
            
            # Verify security is applied
            assert 'security' in spec
    
    def test_service_specific_endpoints(self):
        """Test that each service has its expected specific endpoints."""
        
        # Account Service endpoints
        with open('api/account-service.yaml', 'r') as f:
            account_spec = yaml.safe_load(f)
        
        account_paths = account_spec['paths']
        assert '/accounts/{accountId}' in account_paths
        assert '/accounts/{accountId}/balance' in account_paths
        assert '/accounts/{accountId}/pin/verify' in account_paths
        assert '/accounts/{accountId}/lock' in account_paths
        assert '/accounts/{accountId}/unlock' in account_paths
        
        # Transaction Service endpoints
        with open('api/transaction-service.yaml', 'r') as f:
            transaction_spec = yaml.safe_load(f)
        
        transaction_paths = transaction_spec['paths']
        assert '/transactions/withdraw' in transaction_paths
        assert '/transactions/deposit' in transaction_paths
        assert '/transactions/transfer' in transaction_paths
        assert '/transactions/{transactionId}' in transaction_paths
        assert '/accounts/{accountId}/transactions' in transaction_paths
        
        # Session Service endpoints
        with open('api/session-service.yaml', 'r') as f:
            session_spec = yaml.safe_load(f)
        
        session_paths = session_spec['paths']
        assert '/sessions' in session_paths
        assert '/sessions/{sessionId}' in session_paths
        assert '/sessions/{sessionId}/authenticate' in session_paths
        assert '/sessions/{sessionId}/state' in session_paths
        
        # Audit Service endpoints
        with open('api/audit-service.yaml', 'r') as f:
            audit_spec = yaml.safe_load(f)
        
        audit_paths = audit_spec['paths']
        assert '/audit/events' in audit_paths
        assert '/audit/transactions' in audit_paths
        assert '/audit/security-events' in audit_paths
    
    def test_data_model_completeness(self):
        """Test that PostgreSQL schemas are comprehensive and well-designed."""
        with open('database/schemas.sql', 'r') as f:
            schema_content = f.read()
        
        # Verify schema creation
        assert 'CREATE SCHEMA IF NOT EXISTS accounts' in schema_content
        assert 'CREATE SCHEMA IF NOT EXISTS transactions' in schema_content
        assert 'CREATE SCHEMA IF NOT EXISTS sessions' in schema_content
        assert 'CREATE SCHEMA IF NOT EXISTS audit' in schema_content
        
        # Verify main tables
        assert 'CREATE TABLE accounts.accounts' in schema_content
        assert 'CREATE TABLE transactions.transactions' in schema_content
        assert 'CREATE TABLE sessions.sessions' in schema_content
        assert 'CREATE TABLE audit.audit_events' in schema_content
        
        # Verify data types and constraints
        assert 'account_status AS ENUM' in schema_content
        assert 'transaction_type AS ENUM' in schema_content
        assert 'session_state AS ENUM' in schema_content
        assert 'CHECK (balance >= 0)' in schema_content
        
        # Verify indexes for performance
        assert 'CREATE INDEX' in schema_content
        assert 'idx_accounts_status' in schema_content
        assert 'idx_transactions_source_account' in schema_content
        assert 'idx_sessions_account_id' in schema_content
        
        # Verify triggers and functions
        assert 'CREATE OR REPLACE FUNCTION' in schema_content
        assert 'CREATE TRIGGER' in schema_content
        assert 'update_updated_at_column' in schema_content
        
        # Verify foreign key relationships
        assert 'REFERENCES' in schema_content
        
        # Verify initial data
        assert 'INSERT INTO' in schema_content
        assert 'ACC-1004' in schema_content  # Demo account
    
    def test_service_dependency_documentation_quality(self):
        """Test that service dependencies are thoroughly documented."""
        with open('docs/service-dependencies.md', 'r') as f:
            content = f.read()
        
        # Verify all services are documented
        services = ['Account Service', 'Transaction Service', 'Session Service', 'Audit Service']
        for service in services:
            assert service in content
        
        # Verify dependency information
        assert 'Dependencies' in content
        assert 'Port:' in content
        assert 'Database:' in content
        
        # Verify communication patterns
        assert 'Synchronous Communication' in content
        assert 'Asynchronous Communication' in content
        
        # Verify failure handling
        assert 'Circuit Breaker' in content
        assert 'Retry Policies' in content
        assert 'Fallback Strategies' in content
        
        # Verify security considerations
        assert 'Authentication Flow' in content
        assert 'Authorization Matrix' in content
        
        # Verify deployment information
        assert 'Startup Order' in content
        assert 'Infrastructure Requirements' in content
    
    def test_event_patterns_comprehensive(self):
        """Test that event-driven patterns are comprehensively specified."""
        with open('docs/event-patterns.md', 'r') as f:
            content = f.read()
        
        # Verify event categories
        assert 'Domain Events' in content
        assert 'Integration Events' in content
        assert 'System Events' in content
        
        # Verify specific event types
        expected_events = [
            'AccountCreated',
            'AccountBalanceUpdated', 
            'AccountLocked',
            'TransactionStarted',
            'TransactionCompleted',
            'TransactionFailed',
            'SessionStarted',
            'SessionAuthenticated',
            'SessionExpired',
            'AuditEventRecorded',
            'SecurityEventDetected'
        ]
        
        for event in expected_events:
            assert event in content
        
        # Verify event schema structure
        assert 'eventId' in content
        assert 'eventType' in content
        assert 'correlationId' in content
        assert 'causationId' in content
        
        # Verify processing patterns
        assert 'Event Sourcing Pattern' in content
        assert 'CQRS' in content
        assert 'Saga Pattern' in content
        
        # Verify delivery guarantees
        assert 'At-Least-Once Delivery' in content
        assert 'Ordering Guarantees' in content
        
        # Verify monitoring and security
        assert 'Event Metrics' in content
        assert 'Event Encryption' in content
        assert 'Access Control' in content
        
        # Verify Kafka configuration
        assert 'Kafka Topics Configuration' in content
        assert 'Consumer Groups' in content
    
    def test_api_gateway_integration_fixed(self):
        """Test that API Gateway is properly configured for all services."""
        with open('api/api-gateway.yaml', 'r') as f:
            gateway_config = yaml.safe_load(f)
        
        # Verify it's a Kubernetes ConfigMap
        assert gateway_config['kind'] == 'ConfigMap'
        assert 'data' in gateway_config
        
        # Parse the gateway configuration
        gateway_data = yaml.safe_load(gateway_config['data']['gateway.yaml'])
        
        # Verify routes exist
        assert 'routes' in gateway_data
        routes = gateway_data['routes']
        
        # Verify service routes
        route_paths = [route.get('path', '') for route in routes]
        assert any('/api/v1/accounts' in path for path in route_paths)
        assert any('/api/v1/transactions' in path for path in route_paths)
        assert any('/api/v1/sessions' in path for path in route_paths)
        assert any('/api/v1/audit' in path for path in route_paths)
        
        # Verify load balancing (correct key name)
        assert 'loadBalancing' in gateway_data
        assert 'healthCheck' in gateway_data['loadBalancing']
        
        # Verify security configuration
        assert 'security' in gateway_data
        assert 'rateLimit' in gateway_data['security']
        
        # Verify monitoring and middleware
        assert 'monitoring' in gateway_data
        assert 'middleware' in gateway_data
    
    def test_microservices_architecture_documentation_fixed(self):
        """Test that architecture documentation is comprehensive."""
        with open('docs/microservices-architecture.md', 'r') as f:
            content = f.read()
        
        # Verify architectural concepts
        assert 'Microservices Architecture' in content
        assert 'Service Boundaries' in content
        assert 'Data Flow' in content
        
        # Verify design principles (check for actual content)
        assert 'Domain-Driven Design' in content
        assert 'Database per Service' in content
        assert 'API-First Design' in content
        assert 'Event-Driven Architecture' in content
        assert 'Resilience Patterns' in content
        
        # Verify technology stack
        assert 'PostgreSQL' in content
        assert 'Redis' in content
        assert 'Kafka' in content
        assert 'Kubernetes' in content
    
    def test_cloud_sql_postgresql_compatibility(self):
        """Test that database schemas are compatible with Cloud SQL PostgreSQL."""
        with open('database/schemas.sql', 'r') as f:
            schema_content = f.read()
        
        # Verify PostgreSQL-specific features
        assert 'CREATE EXTENSION IF NOT EXISTS' in schema_content
        assert 'uuid-ossp' in schema_content
        assert 'pgcrypto' in schema_content
        
        # Verify PostgreSQL data types
        assert 'TIMESTAMP WITH TIME ZONE' in schema_content
        assert 'DECIMAL(' in schema_content
        assert 'JSONB' in schema_content
        assert 'INET' in schema_content
        
        # Verify PostgreSQL functions
        assert 'uuid_generate_v4()' in schema_content
        assert 'CURRENT_TIMESTAMP' in schema_content
        
        # Verify proper schema organization
        assert 'SET search_path' in schema_content
    
    def test_cross_service_integration_patterns(self):
        """Test that cross-service integration patterns are properly defined."""
        
        # Check service dependencies
        with open('docs/service-dependencies.md', 'r') as f:
            deps_content = f.read()
        
        # Verify synchronous integration patterns
        assert 'Transaction Service → Account Service' in deps_content
        assert 'Session Service → Account Service' in deps_content
        
        # Verify asynchronous integration patterns  
        assert 'All Services → Audit Service' in deps_content
        assert 'Kafka' in deps_content
        
        # Check event patterns
        with open('docs/event-patterns.md', 'r') as f:
            events_content = f.read()
        
        # Verify event-driven integration
        assert 'Producer:' in events_content
        assert 'Consumers:' in events_content
        assert 'Topic:' in events_content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])