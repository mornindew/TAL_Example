#!/usr/bin/env python3
"""
Test suite for microservices architecture design.
Tests the creation of OpenAPI specifications, service dependency maps,
data models, and event-driven communication patterns.
"""

import pytest
import json
import yaml
import os
from pathlib import Path


class TestMicroservicesArchitecture:
    """Test cases for microservices architecture design."""
    
    def test_account_service_openapi_exists(self):
        """Test that Account Service OpenAPI specification exists."""
        spec_path = Path("api/account-service.yaml")
        assert spec_path.exists(), "Account Service OpenAPI spec should exist"
        
        with open(spec_path, 'r') as f:
            spec = yaml.safe_load(f)
        
        assert spec['openapi'] == '3.0.3'
        assert spec['info']['title'] == 'Account Service'
        assert 'paths' in spec
        assert '/accounts/{accountId}' in spec['paths']
        assert '/accounts/{accountId}/balance' in spec['paths']
        
    def test_transaction_service_openapi_exists(self):
        """Test that Transaction Service OpenAPI specification exists."""
        spec_path = Path("api/transaction-service.yaml")
        assert spec_path.exists(), "Transaction Service OpenAPI spec should exist"
        
        with open(spec_path, 'r') as f:
            spec = yaml.safe_load(f)
        
        assert spec['openapi'] == '3.0.3'
        assert spec['info']['title'] == 'Transaction Service'
        assert '/transactions/withdraw' in spec['paths']
        assert '/transactions/deposit' in spec['paths']
        assert '/transactions/transfer' in spec['paths']
        
    def test_session_service_openapi_exists(self):
        """Test that Session Service OpenAPI specification exists."""
        spec_path = Path("api/session-service.yaml")
        assert spec_path.exists(), "Session Service OpenAPI spec should exist"
        
        with open(spec_path, 'r') as f:
            spec = yaml.safe_load(f)
        
        assert spec['openapi'] == '3.0.3'
        assert spec['info']['title'] == 'Session Service'
        assert '/sessions' in spec['paths']
        assert '/sessions/{sessionId}/authenticate' in spec['paths']
        
    def test_audit_service_openapi_exists(self):
        """Test that Audit Service OpenAPI specification exists."""
        spec_path = Path("api/audit-service.yaml")
        assert spec_path.exists(), "Audit Service OpenAPI spec should exist"
        
        with open(spec_path, 'r') as f:
            spec = yaml.safe_load(f)
        
        assert spec['openapi'] == '3.0.3'
        assert spec['info']['title'] == 'Audit Service'
        assert '/audit/events' in spec['paths']
        assert '/audit/transactions' in spec['paths']
        
    def test_service_dependency_map_exists(self):
        """Test that service dependency map is documented."""
        dep_path = Path("docs/service-dependencies.md")
        assert dep_path.exists(), "Service dependency map should exist"
        
        with open(dep_path, 'r') as f:
            content = f.read()
        
        assert 'Account Service' in content
        assert 'Transaction Service' in content
        assert 'Session Service' in content
        assert 'Audit Service' in content
        assert 'Dependencies' in content
        
    def test_data_model_schemas_exist(self):
        """Test that PostgreSQL data model schemas are defined."""
        schema_path = Path("database/schemas.sql")
        assert schema_path.exists(), "Database schemas should exist"
        
        with open(schema_path, 'r') as f:
            content = f.read()
        
        assert 'CREATE TABLE accounts' in content
        assert 'CREATE TABLE transactions' in content
        assert 'CREATE TABLE sessions' in content
        assert 'CREATE TABLE audit.audit_events' in content
        
    def test_event_patterns_documented(self):
        """Test that event-driven communication patterns are specified."""
        events_path = Path("docs/event-patterns.md")
        assert events_path.exists(), "Event patterns should be documented"
        
        with open(events_path, 'r') as f:
            content = f.read()
        
        assert 'Event-Driven Communication' in content
        assert 'AccountCreated' in content
        assert 'TransactionCompleted' in content
        assert 'SessionStarted' in content
        assert 'AuditEventRecorded' in content
        
    def test_api_gateway_configuration_exists(self):
        """Test that API Gateway configuration is defined."""
        gateway_path = Path("api/api-gateway.yaml")
        assert gateway_path.exists(), "API Gateway config should exist"
        
        with open(gateway_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # The file is a Kubernetes ConfigMap, so check the data section
        assert 'data' in config
        gateway_config = yaml.safe_load(config['data']['gateway.yaml'])
        assert 'routes' in gateway_config
        
        # Check that routes contain the expected service paths
        routes = gateway_config['routes']
        account_route = any('/api/v1/accounts' in str(route.get('path', '')) for route in routes)
        transaction_route = any('/api/v1/transactions' in str(route.get('path', '')) for route in routes)
        assert account_route, "Should have account service route"
        assert transaction_route, "Should have transaction service route"
        
    def test_microservices_architecture_diagram_exists(self):
        """Test that architecture diagram is documented."""
        arch_path = Path("docs/microservices-architecture.md")
        assert arch_path.exists(), "Architecture diagram should exist"
        
        with open(arch_path, 'r') as f:
            content = f.read()
        
        assert 'Microservices Architecture' in content
        assert 'Service Boundaries' in content
        assert 'Data Flow' in content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])