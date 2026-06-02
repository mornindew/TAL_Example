#!/usr/bin/env python3
"""
Test suite for microservices architecture design.
Tests the decomposition of the monolithic TAL ATM system into cloud-native microservices.
"""

import pytest
import yaml
import json
import os
from pathlib import Path

class TestMicroservicesArchitecture:
    """Test the microservices architecture design and API specifications."""
    
    def test_architecture_document_exists(self):
        """Test that the microservices architecture document exists."""
        arch_doc = Path("docs/microservices-architecture.md")
        assert arch_doc.exists(), "Microservices architecture document must exist"
        
    def test_architecture_document_structure(self):
        """Test that the architecture document has required sections."""
        arch_doc = Path("docs/microservices-architecture.md")
        content = arch_doc.read_text()
        
        required_sections = [
            "# Microservices Architecture",
            "## Service Boundaries",
            "## Authentication Service",
            "## Account Service", 
            "## Transaction Service",
            "## Audit Service",
            "## Event-Driven Communication",
            "## Service Mesh Integration",
            "## Cloud-Native Deployment"
        ]
        
        for section in required_sections:
            assert section in content, f"Architecture document must contain {section}"
    
    def test_auth_service_api_spec_exists(self):
        """Test that the authentication service OpenAPI spec exists."""
        api_spec = Path("api-specs/auth-service.yaml")
        assert api_spec.exists(), "Authentication service API spec must exist"
        
    def test_auth_service_api_spec_valid(self):
        """Test that the authentication service API spec is valid OpenAPI 3.0."""
        api_spec = Path("api-specs/auth-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        assert spec_content["openapi"].startswith("3.0"), "Must use OpenAPI 3.0"
        assert "info" in spec_content, "Must have info section"
        assert "paths" in spec_content, "Must have paths section"
        assert "components" in spec_content, "Must have components section"
        
    def test_auth_service_oauth_integration(self):
        """Test that auth service spec includes OAuth 2.0/OIDC integration."""
        api_spec = Path("api-specs/auth-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        # Check for OAuth security schemes
        security_schemes = spec_content.get("components", {}).get("securitySchemes", {})
        oauth_found = any("oauth" in scheme.get("type", "").lower() or 
                         "openIdConnect" in scheme.get("type", "") 
                         for scheme in security_schemes.values())
        assert oauth_found, "Auth service must include OAuth 2.0/OIDC security schemes"
        
    def test_account_service_api_spec_exists(self):
        """Test that the account service OpenAPI spec exists."""
        api_spec = Path("api-specs/account-service.yaml")
        assert api_spec.exists(), "Account service API spec must exist"
        
    def test_account_service_cloud_sql_patterns(self):
        """Test that account service spec includes Cloud SQL data access patterns."""
        api_spec = Path("api-specs/account-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        # Check for database-related components or descriptions
        description = spec_content.get("info", {}).get("description", "")
        assert "Cloud SQL" in description or "database" in description.lower(), \
            "Account service must reference Cloud SQL data access patterns"
            
    def test_transaction_service_api_spec_exists(self):
        """Test that the transaction service OpenAPI spec exists."""
        api_spec = Path("api-specs/transaction-service.yaml")
        assert api_spec.exists(), "Transaction service API spec must exist"
        
    def test_transaction_service_distributed_transactions(self):
        """Test that transaction service spec includes distributed transaction handling."""
        api_spec = Path("api-specs/transaction-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        # Check for transaction-related endpoints
        paths = spec_content.get("paths", {})
        transaction_endpoints = [path for path in paths.keys() 
                               if "transaction" in path.lower() or "transfer" in path.lower()]
        assert len(transaction_endpoints) > 0, "Transaction service must have transaction endpoints"
        
    def test_audit_service_api_spec_exists(self):
        """Test that the audit service OpenAPI spec exists."""
        api_spec = Path("api-specs/audit-service.yaml")
        assert api_spec.exists(), "Audit service API spec must exist"
        
    def test_audit_service_structured_logging(self):
        """Test that audit service spec includes structured logging and compliance."""
        api_spec = Path("api-specs/audit-service.yaml")
        spec_content = yaml.safe_load(api_spec.read_text())
        
        description = spec_content.get("info", {}).get("description", "")
        assert "audit" in description.lower() and "compliance" in description.lower(), \
            "Audit service must reference structured logging and compliance"
            
    def test_all_api_specs_have_event_schemas(self):
        """Test that all API specs include event schemas for event-driven communication."""
        api_specs = [
            "api-specs/auth-service.yaml",
            "api-specs/account-service.yaml", 
            "api-specs/transaction-service.yaml",
            "api-specs/audit-service.yaml"
        ]
        
        for spec_path in api_specs:
            spec_content = yaml.safe_load(Path(spec_path).read_text())
            components = spec_content.get("components", {})
            schemas = components.get("schemas", {})
            
            # Check for event-related schemas
            event_schemas = [schema_name for schema_name in schemas.keys() 
                           if "event" in schema_name.lower()]
            assert len(event_schemas) > 0, f"{spec_path} must include event schemas"
            
    def test_service_mesh_integration_documented(self):
        """Test that service mesh integration strategy is documented."""
        arch_doc = Path("docs/microservices-architecture.md")
        content = arch_doc.read_text()
        
        service_mesh_keywords = ["Istio", "service mesh", "sidecar", "envoy"]
        mesh_mentioned = any(keyword.lower() in content.lower() 
                           for keyword in service_mesh_keywords)
        assert mesh_mentioned, "Architecture must document service mesh integration strategy"
        
    def test_business_capability_alignment(self):
        """Test that services align with business capabilities from TAL analysis."""
        arch_doc = Path("docs/microservices-architecture.md")
        content = arch_doc.read_text()
        
        # Business capabilities extracted from TAL analysis
        tal_capabilities = [
            "authentication", "account management", "transaction processing", 
            "audit", "session management", "PIN verification"
        ]
        
        for capability in tal_capabilities:
            assert capability.lower() in content.lower(), \
                f"Architecture must address {capability} business capability"
                
    def test_gke_deployment_patterns(self):
        """Test that cloud-native deployment patterns for GKE are documented."""
        arch_doc = Path("docs/microservices-architecture.md")
        content = arch_doc.read_text()
        
        gke_keywords = ["GKE", "Kubernetes", "container", "deployment", "cloud-native"]
        gke_mentioned = any(keyword.lower() in content.lower() 
                          for keyword in gke_keywords)
        assert gke_mentioned, "Architecture must document GKE deployment patterns"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])