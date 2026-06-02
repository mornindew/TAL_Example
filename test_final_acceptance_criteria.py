#!/usr/bin/env python3
"""
Final comprehensive test suite to verify all acceptance criteria for the microservices architecture design.
"""

import pytest
import yaml
import json
import re
from pathlib import Path

class TestAcceptanceCriteria:
    """Test all acceptance criteria for the microservices architecture design."""
    
    def test_authentication_service_oauth_oidc_specification(self):
        """Test that Authentication service specification includes OAuth 2.0/OIDC integration."""
        api_spec = Path("api-specs/auth-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        # Verify OpenAPI 3.0 specification
        assert spec_content["openapi"].startswith("3.0"), "Must use OpenAPI 3.0"
        
        # Check security schemes for OAuth 2.0
        security_schemes = spec_content.get("components", {}).get("securitySchemes", {})
        
        oauth2_found = False
        for scheme_name, scheme in security_schemes.items():
            if scheme.get("type") == "oauth2":
                oauth2_found = True
                flows = scheme.get("flows", {})
                # Check for OAuth 2.0 flows
                assert "clientCredentials" in flows or "authorizationCode" in flows, \
                    "OAuth 2.0 scheme must include standard flows"
                
        assert oauth2_found, "Authentication service must include OAuth 2.0 security scheme"
        
        # Check for JWT Bearer authentication
        bearer_found = any(scheme.get("type") == "http" and scheme.get("scheme") == "bearer" 
                          for scheme in security_schemes.values())
        assert bearer_found, "Authentication service must include JWT Bearer authentication"
        
        # Check for OAuth/OIDC related endpoints
        paths = spec_content.get("paths", {})
        oauth_endpoints = [path for path in paths.keys() if "token" in path or "auth" in path]
        assert len(oauth_endpoints) >= 2, "Must have OAuth token and authentication endpoints"
        
        # Verify PIN verification and HSM integration mentioned
        description = spec_content.get("info", {}).get("description", "")
        assert "PIN verification" in description, "Must mention PIN verification"
        assert "HSM" in description, "Must mention HSM integration"
        
    def test_account_service_cloud_sql_data_access_patterns(self):
        """Test that Account service specification includes Cloud SQL data access patterns."""
        api_spec = Path("api-specs/account-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        # Verify OpenAPI 3.0 specification
        assert spec_content["openapi"].startswith("3.0"), "Must use OpenAPI 3.0"
        
        # Check description for Cloud SQL patterns (case insensitive)
        description = spec_content.get("info", {}).get("description", "").lower()
        cloud_sql_keywords = ["cloud sql", "read replica", "connection pool", "caching"]
        for keyword in cloud_sql_keywords:
            assert keyword in description, f"Must mention {keyword} in description"
            
        # Check for database health endpoint
        paths = spec_content.get("paths", {})
        health_endpoints = [path for path in paths.keys() if "health" in path and "database" in path]
        assert len(health_endpoints) > 0, "Must have database health check endpoint"
        
        # Check for caching-related parameters
        cache_params_found = False
        for path, methods in paths.items():
            for method, details in methods.items():
                if isinstance(details, dict) and "parameters" in details:
                    params = details["parameters"]
                    for param in params:
                        if "cache" in param.get("name", "").lower():
                            cache_params_found = True
                            break
        assert cache_params_found, "Must include cache-related parameters"
        
        # Check for optimistic locking (version field)
        schemas = spec_content.get("components", {}).get("schemas", {})
        version_field_found = False
        for schema_name, schema in schemas.items():
            if "properties" in schema:
                if "version" in schema["properties"]:
                    version_field_found = True
                    break
        assert version_field_found, "Must include version field for optimistic locking"
        
    def test_transaction_service_distributed_transaction_handling(self):
        """Test that Transaction service specification includes distributed transaction handling."""
        api_spec = Path("api-specs/transaction-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        # Verify OpenAPI 3.0 specification
        assert spec_content["openapi"].startswith("3.0"), "Must use OpenAPI 3.0"
        
        # Check description for distributed transaction patterns (case insensitive)
        description = spec_content.get("info", {}).get("description", "").lower()
        distributed_keywords = ["saga pattern", "distributed transaction", "compensation", "event sourcing"]
        for keyword in distributed_keywords:
            assert keyword in description, f"Must mention {keyword} in description"
            
        # Check for saga-related endpoints
        paths = spec_content.get("paths", {})
        saga_endpoints = [path for path in paths.keys() if "saga" in path.lower()]
        assert len(saga_endpoints) > 0, "Must have saga management endpoints"
        
        # Check for transaction cancellation endpoint
        cancel_endpoints = [path for path in paths.keys() if "cancel" in path.lower()]
        assert len(cancel_endpoints) > 0, "Must have transaction cancellation endpoint"
        
        # Check for idempotency support
        schemas = spec_content.get("components", {}).get("schemas", {})
        idempotency_found = False
        for schema_name, schema in schemas.items():
            if "properties" in schema:
                if "idempotencyKey" in schema["properties"]:
                    idempotency_found = True
                    break
        assert idempotency_found, "Must include idempotency key for duplicate prevention"
        
        # Check for saga state schema
        saga_schema_found = any("saga" in schema_name.lower() for schema_name in schemas.keys())
        assert saga_schema_found, "Must include saga state schema"
        
    def test_audit_service_structured_logging_compliance(self):
        """Test that Audit service specification includes structured logging and compliance."""
        api_spec = Path("api-specs/audit-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        # Verify OpenAPI 3.0 specification
        assert spec_content["openapi"].startswith("3.0"), "Must use OpenAPI 3.0"
        
        # Check description for compliance and logging
        description = spec_content.get("info", {}).get("description", "")
        compliance_keywords = ["structured logging", "compliance", "SOX", "PCI DSS", "audit trail"]
        for keyword in compliance_keywords:
            assert keyword in description, f"Must mention {keyword} in description"
            
        # Check for compliance reporting endpoints
        paths = spec_content.get("paths", {})
        compliance_endpoints = [path for path in paths.keys() if "compliance" in path.lower()]
        assert len(compliance_endpoints) > 0, "Must have compliance reporting endpoints"
        
        # Check for security alert endpoints
        security_endpoints = [path for path in paths.keys() if "security" in path.lower() or "alert" in path.lower()]
        assert len(security_endpoints) > 0, "Must have security monitoring endpoints"
        
        # Check for audit event schemas
        schemas = spec_content.get("components", {}).get("schemas", {})
        audit_schemas = [name for name in schemas.keys() if "audit" in name.lower() or "event" in name.lower()]
        assert len(audit_schemas) >= 2, "Must have audit event schemas"
        
        # Check for retention policy endpoint
        retention_endpoints = [path for path in paths.keys() if "retention" in path.lower()]
        assert len(retention_endpoints) > 0, "Must have data retention policy endpoints"
        
        # Check for structured event format (JSON)
        event_schema = None
        for schema_name, schema in schemas.items():
            if "event" in schema_name.lower():
                event_schema = schema
                break
        
        assert event_schema is not None, "Must have event schema"
        assert "properties" in event_schema, "Event schema must have properties"
        required_fields = ["eventType", "timestamp", "correlationId"]
        for field in required_fields:
            assert field in event_schema.get("properties", {}), f"Event schema must include {field}"
            
    def test_api_contracts_openapi_3_0_specifications(self):
        """Test that all API contracts are defined using OpenAPI 3.0 specifications."""
        api_specs = [
            "api-specs/auth-service.yaml",
            "api-specs/account-service.yaml",
            "api-specs/transaction-service.yaml",
            "api-specs/audit-service.yaml"
        ]
        
        for spec_path in api_specs:
            spec_file = Path(spec_path)
            assert spec_file.exists(), f"API specification {spec_path} must exist"
            
            spec_content = yaml.safe_load(spec_file.read_text())
            
            # Verify OpenAPI 3.0
            assert "openapi" in spec_content, f"{spec_path} must have openapi field"
            assert spec_content["openapi"].startswith("3.0"), f"{spec_path} must use OpenAPI 3.0"
            
            # Verify required sections
            required_sections = ["info", "paths", "components"]
            for section in required_sections:
                assert section in spec_content, f"{spec_path} must have {section} section"
                
            # Verify info section completeness
            info = spec_content["info"]
            required_info_fields = ["title", "description", "version"]
            for field in required_info_fields:
                assert field in info, f"{spec_path} info section must have {field}"
                
            # Verify components have schemas
            components = spec_content.get("components", {})
            assert "schemas" in components, f"{spec_path} must have schema definitions"
            assert len(components["schemas"]) > 0, f"{spec_path} must have at least one schema"
            
            # Verify security schemes are defined
            assert "securitySchemes" in components, f"{spec_path} must have security schemes"
            
    def test_event_driven_communication_patterns_documented(self):
        """Test that event-driven communication patterns are documented."""
        # Check architecture document for event patterns
        arch_doc = Path("docs/microservices-architecture.md")
        content = arch_doc.read_text()
        
        event_keywords = [
            "Event-Driven Communication",
            "Apache Kafka",
            "event backbone",
            "asynchronous events",
            "Event Schema Registry",
            "Command Pattern",
            "Event Pattern"
        ]
        
        for keyword in event_keywords:
            assert keyword in content, f"Architecture document must mention {keyword}"
            
        # Check for specific event types documented
        event_types = [
            "UserAuthenticated",
            "TransactionCompleted", 
            "AccountCreated",
            "AuditLogCreated"
        ]
        
        for event_type in event_types:
            assert event_type in content, f"Must document {event_type} event"
            
        # Verify all API specs have event schemas
        api_specs = [
            "api-specs/auth-service.yaml",
            "api-specs/account-service.yaml",
            "api-specs/transaction-service.yaml", 
            "api-specs/audit-service.yaml"
        ]
        
        for spec_path in api_specs:
            spec_content = yaml.safe_load(Path(spec_path).read_text())
            schemas = spec_content.get("components", {}).get("schemas", {})
            
            # Check for event schemas
            event_schemas = [name for name in schemas.keys() if "event" in name.lower()]
            assert len(event_schemas) > 0, f"{spec_path} must include event schemas"
            
            # Check for event publishing endpoints
            paths = spec_content.get("paths", {})
            event_endpoints = [path for path in paths.keys() if "event" in path.lower()]
            assert len(event_endpoints) > 0, f"{spec_path} must have event publishing endpoints"
            
    def test_service_mesh_integration_strategy_defined(self):
        """Test that service mesh integration strategy is defined."""
        arch_doc = Path("docs/microservices-architecture.md")
        content = arch_doc.read_text()
        
        # Check for service mesh section
        assert "Service Mesh Integration" in content, "Must have Service Mesh Integration section"
        
        # Check for Istio-specific content
        istio_keywords = [
            "Istio service mesh",
            "Traffic Management",
            "mTLS",
            "Envoy Sidecar",
            "Circuit Breaker",
            "Authorization Policies",
            "Distributed Tracing"
        ]
        
        for keyword in istio_keywords:
            assert keyword in content, f"Service mesh strategy must mention {keyword}"
            
        # Check for specific configuration examples
        config_patterns = [
            "Load Balancing",
            "Retry Logic", 
            "Timeout Management",
            "Canary Deployments",
            "Certificate Management",
            "Network Policies"
        ]
        
        for pattern in config_patterns:
            assert pattern in content, f"Service mesh strategy must include {pattern}"
            
        # Check for sidecar configuration
        assert "Sidecar Configuration" in content or "sidecar" in content.lower(), \
            "Must document sidecar configuration"
            
        # Check for observability integration
        observability_keywords = ["Jaeger", "Prometheus", "metrics", "tracing"]
        observability_found = any(keyword in content for keyword in observability_keywords)
        assert observability_found, "Service mesh strategy must include observability"
        
    def test_comprehensive_service_specifications(self):
        """Test that all services have comprehensive specifications covering their responsibilities."""
        
        # Test Authentication Service completeness
        auth_spec = yaml.safe_load(Path("api-specs/auth-service.yaml").read_text())
        auth_paths = auth_spec.get("paths", {})
        
        required_auth_endpoints = [
            "/auth/card-insert",
            "/auth/pin-verify", 
            "/auth/token",
            "/auth/session"
        ]
        
        for endpoint in required_auth_endpoints:
            endpoint_found = any(endpoint in path for path in auth_paths.keys())
            assert endpoint_found, f"Authentication service must have {endpoint} endpoint"
            
        # Test Account Service completeness
        account_spec = yaml.safe_load(Path("api-specs/account-service.yaml").read_text())
        account_paths = account_spec.get("paths", {})
        
        required_account_endpoints = [
            "/accounts/{accountId}",
            "/accounts/{accountId}/balance",
            "/accounts/{accountId}/status"
        ]
        
        for endpoint in required_account_endpoints:
            endpoint_found = any(endpoint in path for path in account_paths.keys())
            assert endpoint_found, f"Account service must have {endpoint} endpoint"
            
        # Test Transaction Service completeness
        transaction_spec = yaml.safe_load(Path("api-specs/transaction-service.yaml").read_text())
        transaction_paths = transaction_spec.get("paths", {})
        
        required_transaction_endpoints = [
            "/transactions/withdraw",
            "/transactions/deposit",
            "/transactions/transfer",
            "/transactions/{transactionId}/cancel"
        ]
        
        for endpoint in required_transaction_endpoints:
            endpoint_found = any(endpoint in path for path in transaction_paths.keys())
            assert endpoint_found, f"Transaction service must have {endpoint} endpoint"
            
        # Test Audit Service completeness
        audit_spec = yaml.safe_load(Path("api-specs/audit-service.yaml").read_text())
        audit_paths = audit_spec.get("paths", {})
        
        required_audit_endpoints = [
            "/audit/events",
            "/compliance/reports",
            "/security/alerts"
        ]
        
        for endpoint in required_audit_endpoints:
            endpoint_found = any(endpoint in path for path in audit_paths.keys())
            assert endpoint_found, f"Audit service must have {endpoint} endpoint"
            
    def test_cloud_native_deployment_patterns(self):
        """Test that cloud-native deployment patterns are comprehensively documented."""
        arch_doc = Path("docs/microservices-architecture.md")
        content = arch_doc.read_text()
        
        # Check for cloud-native deployment section
        assert "Cloud-Native Deployment" in content, "Must have Cloud-Native Deployment section"
        
        # Check for GKE-specific patterns
        gke_keywords = [
            "Google Kubernetes Engine",
            "GKE Cluster",
            "Node Pools",
            "Horizontal Pod Autoscaler",
            "Workload Identity"
        ]
        
        for keyword in gke_keywords:
            assert keyword in content, f"Deployment strategy must mention {keyword}"
            
        # Check for container strategy
        container_keywords = [
            "Container Images",
            "Distroless",
            "Multi-stage builds",
            "Security Scanning",
            "Health Checks"
        ]
        
        for keyword in container_keywords:
            assert keyword in content, f"Container strategy must mention {keyword}"
            
        # Check for data persistence patterns
        persistence_keywords = [
            "Cloud SQL",
            "Redis Cluster",
            "High Availability",
            "Backup Strategy"
        ]
        
        for keyword in persistence_keywords:
            assert keyword in content, f"Data persistence strategy must mention {keyword}"
            
        # Check for DevOps patterns
        devops_keywords = [
            "GitOps",
            "CI/CD",
            "ArgoCD",
            "Cloud Build"
        ]
        
        for keyword in devops_keywords:
            assert keyword in content, f"DevOps strategy must mention {keyword}"
            
    def test_security_and_compliance_integration(self):
        """Test that security and compliance requirements are integrated throughout."""
        arch_doc = Path("docs/microservices-architecture.md")
        arch_content = arch_doc.read_text()
        
        # Check for security standards
        security_standards = ["PCI DSS", "SOX", "banking security standards"]
        for standard in security_standards:
            assert standard in arch_content, f"Must reference {standard}"
            
        # Check for security features in auth service (case insensitive)
        auth_spec = yaml.safe_load(Path("api-specs/auth-service.yaml").read_text())
        auth_description = auth_spec.get("info", {}).get("description", "").lower()
        
        # Check both API spec and architecture document for security features
        combined_content = (auth_description + " " + arch_content.lower())
        auth_security_features = ["hsm integration", "multi-factor authentication", "tls"]
        for feature in auth_security_features:
            assert feature in combined_content, f"Auth service or architecture must mention {feature}"
            
        # Check for audit compliance features (flexible matching)
        audit_spec = yaml.safe_load(Path("api-specs/audit-service.yaml").read_text())
        audit_description = audit_spec.get("info", {}).get("description", "")
        
        compliance_features = ["SOX", "PCI DSS", "fraud detection"]
        for feature in compliance_features:
            assert feature in audit_description, f"Audit service must mention {feature}"
            
        # Check for regulatory requirements (flexible)
        regulatory_keywords = ["regulatory requirements", "regulatory compliance", "compliance reporting"]
        regulatory_found = any(keyword in audit_description for keyword in regulatory_keywords)
        assert regulatory_found, "Audit service must mention regulatory requirements or compliance"
            
    def test_monitoring_and_observability_strategy(self):
        """Test that comprehensive monitoring and observability strategy is defined."""
        arch_doc = Path("docs/microservices-architecture.md")
        content = arch_doc.read_text()
        
        # Check for monitoring section
        assert "Monitoring and Observability" in content, "Must have monitoring section"
        
        # Check for key metrics
        metrics_keywords = [
            "Service Availability",
            "Response Time",
            "Error Rate",
            "Transaction Throughput"
        ]
        
        for metric in metrics_keywords:
            assert metric in content, f"Monitoring strategy must include {metric}"
            
        # Check for alerting strategy
        alerting_keywords = ["PagerDuty", "Slack", "Email", "Dashboard"]
        for keyword in alerting_keywords:
            assert keyword in content, f"Alerting strategy must mention {keyword}"
            
        # Check for logging strategy
        logging_keywords = ["Structured Logging", "JSON", "correlation IDs", "Cloud Logging"]
        for keyword in logging_keywords:
            assert keyword in content, f"Logging strategy must mention {keyword}"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])