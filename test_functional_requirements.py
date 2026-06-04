#!/usr/bin/env python3
"""
Test suite for functional requirements extraction from TAL modules.
Verifies that business logic, data structures, transaction flows, 
and API contracts are properly documented.
"""

import json
import os
import unittest
from pathlib import Path


class TestFunctionalRequirements(unittest.TestCase):
    """Test functional requirements documentation for each TAL module."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.docs_dir = Path("docs/functional_requirements")
        self.expected_files = [
            "ATMSVR_requirements.md",
            "TRANSACT_requirements.md", 
            "DBACCESS_requirements.md",
            "SESSION_requirements.md",
            "CARDPIN_requirements.md",
            "LOGGER_requirements.md",
            "api_contracts.json",
            "data_structures.md",
            "transaction_flows.md",
            "error_handling.md"
        ]
    
    def test_documentation_files_exist(self):
        """Test that all required documentation files are created."""
        for filename in self.expected_files:
            file_path = self.docs_dir / filename
            self.assertTrue(file_path.exists(), f"Missing documentation file: {filename}")
    
    def test_atmsvr_business_logic_documented(self):
        """Test ATMSVR business logic is properly documented."""
        doc_path = self.docs_dir / "ATMSVR_requirements.md"
        content = doc_path.read_text()
        
        # Verify key business logic elements are documented
        self.assertIn("Request/Reply Message Processing", content)
        self.assertIn("PATHWAY Server Framework", content)
        self.assertIn("Message Dispatch Logic", content)
        self.assertIn("Session State Validation", content)
        self.assertIn("Terminal Connection Management", content)
        
        # Verify specific procedures are documented
        self.assertIn("ATM_SERVER_MAIN", content)
        self.assertIn("DISPATCH_REQUEST", content)
        self.assertIn("HANDLE_CARD_INSERT", content)
        self.assertIn("HANDLE_PIN_ENTRY", content)
        self.assertIn("HANDLE_WITHDRAW", content)
        self.assertIn("HANDLE_DEPOSIT", content)
        self.assertIn("HANDLE_TRANSFER", content)
        self.assertIn("HANDLE_BALANCE_INQ", content)
        self.assertIn("HANDLE_SESSION_END", content)
    
    def test_transact_business_logic_documented(self):
        """Test TRANSACT business logic is properly documented."""
        doc_path = self.docs_dir / "TRANSACT_requirements.md"
        content = doc_path.read_text()
        
        # Verify core transaction logic is documented
        self.assertIn("ACID Transaction Processing", content)
        self.assertIn("TMF Transaction Lifecycle", content)
        self.assertIn("Business Rule Validation", content)
        self.assertIn("Account Balance Management", content)
        self.assertIn("Audit Trail Generation", content)
        
        # Verify specific procedures are documented
        self.assertIn("VERIFY_PIN", content)
        self.assertIn("DEBIT_ACCOUNT", content)
        self.assertIn("CREDIT_ACCOUNT", content)
        self.assertIn("TRANSFER_FUNDS", content)
        self.assertIn("GET_ACCOUNT_BALANCE", content)
    
    def test_dbaccess_business_logic_documented(self):
        """Test DBACCESS business logic is properly documented."""
        doc_path = self.docs_dir / "DBACCESS_requirements.md"
        content = doc_path.read_text()
        
        # Verify database access patterns are documented
        self.assertIn("Enscribe File Operations", content)
        self.assertIn("Key-Sequenced File Access", content)
        self.assertIn("Record Locking Strategy", content)
        self.assertIn("Audit Log Management", content)
        
        # Verify specific procedures are documented
        self.assertIn("OPEN_ACCOUNT_DB", content)
        self.assertIn("READ_ACCOUNT_RECORD", content)
        self.assertIn("READ_ACCOUNT_FOR_UPDATE", content)
        self.assertIn("UPDATE_ACCOUNT_RECORD", content)
        self.assertIn("WRITE_AUDIT_RECORD", content)
    
    def test_session_business_logic_documented(self):
        """Test SESSION business logic is properly documented."""
        doc_path = self.docs_dir / "SESSION_requirements.md"
        content = doc_path.read_text()
        
        # Verify session management logic is documented
        self.assertIn("Session State Machine", content)
        self.assertIn("TMF Transaction Wrappers", content)
        self.assertIn("PIN Attempt Tracking", content)
        self.assertIn("Session Lifecycle Management", content)
        
        # Verify specific procedures are documented
        self.assertIn("INIT_SESSION", content)
        self.assertIn("SET_SESSION_ACCOUNT", content)
        self.assertIn("BEGIN_TMF_TRANSACTION", content)
        self.assertIn("COMMIT_TMF_TRANSACTION", content)
        self.assertIn("ABORT_TMF_TRANSACTION", content)
    
    def test_cardpin_business_logic_documented(self):
        """Test CARDPIN business logic is properly documented."""
        doc_path = self.docs_dir / "CARDPIN_requirements.md"
        content = doc_path.read_text()
        
        # Verify card/PIN processing logic is documented
        self.assertIn("Card Reader Interface", content)
        self.assertIn("PIN Entry Processing", content)
        self.assertIn("Account Validation", content)
        self.assertIn("Security Controls", content)
        self.assertIn("Account Lockout Logic", content)
        
        # Verify specific procedures are documented
        self.assertIn("PROCESS_CARD_INSERT", content)
        self.assertIn("PROCESS_PIN_ENTRY", content)
        self.assertIn("LOCK_ACCOUNT", content)
        self.assertIn("EJECT_CARD", content)
    
    def test_logger_business_logic_documented(self):
        """Test LOGGER business logic is properly documented."""
        doc_path = self.docs_dir / "LOGGER_requirements.md"
        content = doc_path.read_text()
        
        # Verify logging logic is documented
        self.assertIn("EMS Event Management", content)
        self.assertIn("Audit Trail Logging", content)
        self.assertIn("Security Event Tracking", content)
        self.assertIn("Transaction Logging", content)
        
        # Verify specific procedures are documented
        self.assertIn("WRITE_EMS_EVENT", content)
        self.assertIn("LOG_TXN_COMMIT", content)
        self.assertIn("LOG_TXN_ABORT", content)
        self.assertIn("LOG_PIN_FAILURE", content)
        self.assertIn("LOG_ACCOUNT_LOCKED", content)
    
    def test_api_contracts_defined(self):
        """Test that API contracts are properly defined for microservices."""
        api_path = self.docs_dir / "api_contracts.json"
        with open(api_path) as f:
            contracts = json.load(f)
        
        # Verify each microservice has API contract
        expected_services = [
            "atm-gateway-service",
            "transaction-service", 
            "account-service",
            "session-service",
            "card-pin-service",
            "audit-service"
        ]
        
        for service in expected_services:
            self.assertIn(service, contracts)
            service_contract = contracts[service]
            
            # Verify contract structure
            self.assertIn("endpoints", service_contract)
            self.assertIn("data_models", service_contract)
            self.assertIn("error_codes", service_contract)
            
            # Verify endpoints have required fields
            for endpoint in service_contract["endpoints"]:
                self.assertIn("path", endpoint)
                self.assertIn("method", endpoint)
                self.assertIn("request_schema", endpoint)
                self.assertIn("response_schema", endpoint)
    
    def test_data_structures_mapped(self):
        """Test that data structures and relationships are mapped."""
        doc_path = self.docs_dir / "data_structures.md"
        content = doc_path.read_text()
        
        # Verify core data structures are documented
        self.assertIn("account_rec", content)
        self.assertIn("audit_rec", content)
        self.assertIn("session_rec", content)
        self.assertIn("atm_request_msg", content)
        self.assertIn("atm_reply_msg", content)
        self.assertIn("card_data_msg", content)
        self.assertIn("pin_entry_msg", content)
        
        # Verify relationships are documented
        self.assertIn("Entity Relationships", content)
        self.assertIn("Data Flow Mapping", content)
        self.assertIn("Microservice Data Boundaries", content)
    
    def test_transaction_flows_documented(self):
        """Test that transaction flows are documented."""
        doc_path = self.docs_dir / "transaction_flows.md"
        content = doc_path.read_text()
        
        # Verify transaction flows are documented
        self.assertIn("Card Insert Flow", content)
        self.assertIn("PIN Entry Flow", content)
        self.assertIn("Withdrawal Flow", content)
        self.assertIn("Deposit Flow", content)
        self.assertIn("Transfer Flow", content)
        self.assertIn("Balance Inquiry Flow", content)
        self.assertIn("Session End Flow", content)
        
        # Verify TMF transaction patterns are documented
        self.assertIn("TMF Transaction Lifecycle", content)
        self.assertIn("ACID Properties", content)
        self.assertIn("Error Recovery", content)
    
    def test_error_handling_documented(self):
        """Test that error handling is documented."""
        doc_path = self.docs_dir / "error_handling.md"
        content = doc_path.read_text()
        
        # Verify error handling patterns are documented
        self.assertIn("Error Code Mapping", content)
        self.assertIn("Transaction Rollback", content)
        self.assertIn("Session Recovery", content)
        self.assertIn("Audit Trail on Errors", content)
        
        # Verify specific error scenarios are documented
        self.assertIn("STATUS_ERR_INVALID_AMT", content)
        self.assertIn("STATUS_ERR_INSUFF_FUNDS", content)
        self.assertIn("STATUS_ERR_PIN_FAIL", content)
        self.assertIn("STATUS_ERR_ACCT_LOCKED", content)
        self.assertIn("STATUS_ERR_TMF", content)


if __name__ == "__main__":
    unittest.main()