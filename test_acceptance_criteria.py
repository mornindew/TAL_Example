#!/usr/bin/env python3
"""
Comprehensive acceptance criteria verification test.
Validates that all four acceptance criteria are fully met.
"""

import json
import os
import unittest
from pathlib import Path


class TestAcceptanceCriteria(unittest.TestCase):
    """Test that all acceptance criteria are fully satisfied."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.docs_dir = Path("docs/functional_requirements")
        self.src_dir = Path("src")
    
    def test_business_logic_documented_for_each_tal_procedure(self):
        """Verify business logic is documented for each TAL procedure."""
        
        # Get all TAL modules
        tal_modules = [
            "ATMSVR", "TRANSACT", "DBACCESS", 
            "SESSION", "CARDPIN", "LOGGER"
        ]
        
        for module in tal_modules:
            with self.subTest(module=module):
                doc_path = self.docs_dir / f"{module}_requirements.md"
                self.assertTrue(doc_path.exists(), f"Missing requirements doc for {module}")
                
                content = doc_path.read_text()
                
                # Verify business logic section exists
                self.assertIn("## Business Logic", content)
                self.assertIn("## Procedures", content)
                
                # Verify specific business logic elements are documented
                if module == "ATMSVR":
                    self.assertIn("Request/Reply Message Processing", content)
                    self.assertIn("PATHWAY Server Framework", content)
                    self.assertIn("Message Dispatch Logic", content)
                elif module == "TRANSACT":
                    self.assertIn("ACID Transaction Processing", content)
                    self.assertIn("TMF Transaction Lifecycle", content)
                    self.assertIn("Business Rule Validation", content)
                elif module == "DBACCESS":
                    self.assertIn("Enscribe File Operations", content)
                    self.assertIn("Key-Sequenced File Access", content)
                    self.assertIn("Record Locking Strategy", content)
                elif module == "SESSION":
                    self.assertIn("Session State Machine", content)
                    self.assertIn("TMF Transaction Wrappers", content)
                elif module == "CARDPIN":
                    self.assertIn("Card Reader Interface", content)
                    self.assertIn("PIN Entry Processing", content)
                elif module == "LOGGER":
                    self.assertIn("EMS Event Management", content)
                    self.assertIn("Audit Trail Logging", content)
    
    def test_data_structures_and_relationships_mapped(self):
        """Verify data structures and relationships are comprehensively mapped."""
        
        doc_path = self.docs_dir / "data_structures.md"
        self.assertTrue(doc_path.exists(), "Missing data structures documentation")
        
        content = doc_path.read_text()
        
        # Verify core data structures are documented
        core_structures = [
            "account_rec", "audit_rec", "session_rec",
            "atm_request_msg", "atm_reply_msg", 
            "card_data_msg", "pin_entry_msg"
        ]
        
        for structure in core_structures:
            with self.subTest(structure=structure):
                self.assertIn(structure, content)
        
        # Verify relationships are documented
        relationship_sections = [
            "Entity Relationships",
            "Data Flow Mapping", 
            "Microservice Data Boundaries"
        ]
        
        for section in relationship_sections:
            with self.subTest(section=section):
                self.assertIn(section, content)
        
        # Verify specific relationships are documented
        relationships = [
            "Account → Audit Trail",
            "Session → Account",
            "Terminal → Session",
            "Transaction → Audit"
        ]
        
        for relationship in relationships:
            with self.subTest(relationship=relationship):
                self.assertIn(relationship, content)
    
    def test_transaction_flows_and_error_handling_documented(self):
        """Verify transaction flows and error handling are comprehensively documented."""
        
        # Test transaction flows
        flows_doc = self.docs_dir / "transaction_flows.md"
        self.assertTrue(flows_doc.exists(), "Missing transaction flows documentation")
        
        flows_content = flows_doc.read_text()
        
        # Verify all major transaction flows are documented
        transaction_flows = [
            "Card Insert Flow",
            "PIN Entry Flow", 
            "Withdrawal Flow",
            "Deposit Flow",
            "Transfer Flow",
            "Balance Inquiry Flow",
            "Session End Flow"
        ]
        
        for flow in transaction_flows:
            with self.subTest(flow=flow):
                self.assertIn(flow, flows_content)
        
        # Verify TMF transaction patterns are documented
        tmf_patterns = [
            "TMF Transaction Lifecycle",
            "ACID Properties",
            "Error Recovery"
        ]
        
        for pattern in tmf_patterns:
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, flows_content)
        
        # Test error handling
        error_doc = self.docs_dir / "error_handling.md"
        self.assertTrue(error_doc.exists(), "Missing error handling documentation")
        
        error_content = error_doc.read_text()
        
        # Verify error handling patterns are documented
        error_patterns = [
            "Error Code Mapping",
            "Transaction Rollback",
            "Session Recovery",
            "Audit Trail on Errors"
        ]
        
        for pattern in error_patterns:
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, error_content)
        
        # Verify specific error codes are documented
        error_codes = [
            "STATUS_ERR_INVALID_AMT",
            "STATUS_ERR_INSUFF_FUNDS",
            "STATUS_ERR_PIN_FAIL",
            "STATUS_ERR_ACCT_LOCKED",
            "STATUS_ERR_TMF"
        ]
        
        for code in error_codes:
            with self.subTest(error_code=code):
                self.assertIn(code, error_content)
    
    def test_api_contracts_defined_for_each_future_microservice(self):
        """Verify API contracts are defined for each future microservice."""
        
        api_doc = self.docs_dir / "api_contracts.json"
        self.assertTrue(api_doc.exists(), "Missing API contracts documentation")
        
        with open(api_doc) as f:
            contracts = json.load(f)
        
        # Verify all expected microservices have contracts
        expected_services = [
            "atm-gateway-service",
            "transaction-service",
            "account-service", 
            "session-service",
            "card-pin-service",
            "audit-service"
        ]
        
        for service in expected_services:
            with self.subTest(service=service):
                self.assertIn(service, contracts)
                
                service_contract = contracts[service]
                
                # Verify contract structure
                required_sections = ["endpoints", "data_models", "error_codes"]
                for section in required_sections:
                    self.assertIn(section, service_contract)
                
                # Verify endpoints have required fields
                self.assertIsInstance(service_contract["endpoints"], list)
                self.assertGreater(len(service_contract["endpoints"]), 0)
                
                for endpoint in service_contract["endpoints"]:
                    required_fields = ["path", "method", "request_schema", "response_schema"]
                    for field in required_fields:
                        self.assertIn(field, endpoint)
                
                # Verify data models exist
                self.assertIsInstance(service_contract["data_models"], dict)
                
                # Verify error codes exist
                self.assertIsInstance(service_contract["error_codes"], dict)
        
        # Verify specific API endpoints exist for key operations
        gateway_endpoints = [ep["path"] for ep in contracts["atm-gateway-service"]["endpoints"]]
        expected_gateway_endpoints = [
            "/api/v1/card-insert",
            "/api/v1/pin-entry",
            "/api/v1/withdraw",
            "/api/v1/deposit", 
            "/api/v1/transfer",
            "/api/v1/balance-inquiry",
            "/api/v1/session-end"
        ]
        
        for endpoint in expected_gateway_endpoints:
            with self.subTest(endpoint=endpoint):
                self.assertIn(endpoint, gateway_endpoints)
    
    def test_comprehensive_coverage_of_tal_modules(self):
        """Verify all TAL modules are covered in functional requirements."""
        
        # Get all TAL source files
        tal_files = list(self.src_dir.glob("*.TAL"))
        tal_modules = [f.stem for f in tal_files if f.stem not in ["ATMDEF", "BUILD", "BINDFILE", "SETUPDB"]]
        
        # Verify each module has requirements documentation
        for module in tal_modules:
            with self.subTest(module=module):
                doc_path = self.docs_dir / f"{module}_requirements.md"
                self.assertTrue(doc_path.exists(), f"Missing requirements for {module}")
                
                content = doc_path.read_text()
                
                # Verify minimum required sections
                required_sections = [
                    "## Overview",
                    "## Business Logic", 
                    "## Procedures",
                    "## Microservice Mapping"
                ]
                
                for section in required_sections:
                    self.assertIn(section, content, f"Missing {section} in {module}")
    
    def test_microservice_architecture_mapping(self):
        """Verify TAL modules are properly mapped to future microservices."""
        
        # Expected mapping from TAL modules to microservices
        expected_mappings = {
            "ATMSVR": "ATM Gateway Service",
            "TRANSACT": "Transaction Service",
            "DBACCESS": "Account Service",
            "SESSION": "Session Service", 
            "CARDPIN": "Card-PIN Service",
            "LOGGER": "Audit Service"
        }
        
        for tal_module, expected_service in expected_mappings.items():
            with self.subTest(tal_module=tal_module):
                doc_path = self.docs_dir / f"{tal_module}_requirements.md"
                content = doc_path.read_text()
                
                # Verify microservice mapping section exists and contains expected service
                self.assertIn("## Microservice Mapping", content)
                self.assertIn(expected_service, content)


if __name__ == "__main__":
    unittest.main()