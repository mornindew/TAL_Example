#!/usr/bin/env python3
"""
Test suite for business logic specifications extraction from TAL modules.
Tests verify that all business rules, transaction flows, and data structures
are properly documented for microservices rewrite.
"""

import unittest
import json
import os
from pathlib import Path

class TestBusinessSpecifications(unittest.TestCase):
    """Test that business specifications are properly extracted and documented."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.specs_dir = Path("docs/business-specs")
        
    def test_transact_business_rules_documented(self):
        """Test that TRANSACT.TAL business rules are documented."""
        transact_spec = self.specs_dir / "transaction-service-spec.md"
        self.assertTrue(transact_spec.exists(), "Transaction service specification must exist")
        
        content = transact_spec.read_text()
        
        # Verify business rules are documented
        self.assertIn("## Business Rules", content)
        self.assertIn("LIMIT_WITHDRAWAL_MAX", content)
        self.assertIn("LIMIT_DEPOSIT_MAX", content)
        self.assertIn("LIMIT_TRANSFER_MAX", content)
        self.assertIn("PIN verification", content)
        self.assertIn("Insufficient", content)  # More flexible check
        self.assertIn("ACID transaction", content)
        
        # Verify transaction flows are documented
        self.assertIn("## Transaction Flows", content)
        self.assertIn("DEBIT_ACCOUNT", content)
        self.assertIn("CREDIT_ACCOUNT", content)
        self.assertIn("TRANSFER_FUNDS", content)
        self.assertIn("VERIFY_PIN", content)
        self.assertIn("GET_ACCOUNT_BALANCE", content)
        
    def test_session_management_flows_documented(self):
        """Test that SESSION.TAL session management flows are documented."""
        session_spec = self.specs_dir / "session-service-spec.md"
        self.assertTrue(session_spec.exists(), "Session service specification must exist")
        
        content = session_spec.read_text()
        
        # Verify session state management
        self.assertIn("## Session State Management", content)
        self.assertIn("STATE_IDLE", content)
        self.assertIn("STATE_CARD_READ", content)
        self.assertIn("STATE_PIN_ENTRY", content)
        self.assertIn("STATE_AUTHED", content)
        self.assertIn("STATE_TXN_SELECT", content)
        
        # Verify TMF transaction lifecycle
        self.assertIn("## TMF Transaction Lifecycle", content)
        self.assertIn("BEGIN_TMF_TRANSACTION", content)
        self.assertIn("COMMIT_TMF_TRANSACTION", content)
        self.assertIn("ABORT_TMF_TRANSACTION", content)
        
        # Verify PIN attempt management
        self.assertIn("MAX_PIN_ATTEMPTS", content)
        self.assertIn("INCREMENT_PIN_ATTEMPTS", content)
        
    def test_database_schema_requirements_documented(self):
        """Test that DBACCESS.TAL database schema requirements are documented."""
        db_spec = self.specs_dir / "database-service-spec.md"
        self.assertTrue(db_spec.exists(), "Database service specification must exist")
        
        content = db_spec.read_text()
        
        # Verify data structures are documented
        self.assertIn("## Data Structures", content)
        self.assertIn("account_rec", content)
        self.assertIn("audit_rec", content)
        self.assertIn("session_rec", content)
        
        # Verify database operations
        self.assertIn("## Database Operations", content)
        self.assertIn("READ_ACCOUNT_RECORD", content)
        self.assertIn("READ_ACCOUNT_FOR_UPDATE", content)
        self.assertIn("UPDATE_ACCOUNT_RECORD", content)
        self.assertIn("WRITE_AUDIT_RECORD", content)
        
        # Verify Enscribe file specifications
        self.assertIn("ACCOUNTS", content)
        self.assertIn("AUDITLOG", content)
        self.assertIn("key-sequenced", content)
        
    def test_api_contract_specifications_defined(self):
        """Test that API contract specifications are defined for each service boundary."""
        api_spec = self.specs_dir / "api-contracts.json"
        self.assertTrue(api_spec.exists(), "API contracts specification must exist")
        
        with open(api_spec) as f:
            contracts = json.load(f)
        
        # Verify service boundaries are defined
        self.assertIn("transaction-service", contracts)
        self.assertIn("session-service", contracts)
        self.assertIn("database-service", contracts)
        
        # Verify transaction service API
        txn_api = contracts["transaction-service"]
        self.assertIn("endpoints", txn_api)
        self.assertIn("/verify-pin", txn_api["endpoints"])
        self.assertIn("/debit-account", txn_api["endpoints"])
        self.assertIn("/credit-account", txn_api["endpoints"])
        self.assertIn("/transfer-funds", txn_api["endpoints"])
        self.assertIn("/get-balance", txn_api["endpoints"])
        
        # Verify session service API
        session_api = contracts["session-service"]
        self.assertIn("endpoints", session_api)
        self.assertIn("/init-session", session_api["endpoints"])
        self.assertIn("/set-account", session_api["endpoints"])
        self.assertIn("/advance-state", session_api["endpoints"])
        self.assertIn("/end-session", session_api["endpoints"])
        
        # Verify database service API
        db_api = contracts["database-service"]
        self.assertIn("endpoints", db_api)
        self.assertIn("/read-account", db_api["endpoints"])
        self.assertIn("/update-account", db_api["endpoints"])
        self.assertIn("/write-audit", db_api["endpoints"])
        
    def test_atmdef_constants_documented(self):
        """Test that ATMDEF.TAL constants and structures are documented."""
        constants_spec = self.specs_dir / "system-constants.md"
        self.assertTrue(constants_spec.exists(), "System constants specification must exist")
        
        content = constants_spec.read_text()
        
        # Verify status codes are documented
        self.assertIn("## Status Codes", content)
        self.assertIn("STATUS_SUCCESS", content)
        self.assertIn("STATUS_ERR_INVALID_AMT", content)
        self.assertIn("STATUS_ERR_INSUFF_FUNDS", content)
        
        # Verify transaction types are documented
        self.assertIn("## Transaction Types", content)
        self.assertIn("TXN_WITHDRAWAL", content)
        self.assertIn("TXN_DEPOSIT", content)
        self.assertIn("TXN_TRANSFER_DR", content)
        
        # Verify business limits are documented
        self.assertIn("## Business Limits", content)
        self.assertIn("LIMIT_WITHDRAWAL_MAX", content)
        self.assertIn("LIMIT_DEPOSIT_MAX", content)
        self.assertIn("LIMIT_TRANSFER_MAX", content)
        
    def test_microservices_decomposition_documented(self):
        """Test that microservices decomposition strategy is documented."""
        decomp_spec = self.specs_dir / "microservices-decomposition.md"
        self.assertTrue(decomp_spec.exists(), "Microservices decomposition must exist")
        
        content = decomp_spec.read_text()
        
        # Verify service boundaries are explained
        self.assertIn("## Service Boundaries", content)
        self.assertIn("Transaction Service", content)
        self.assertIn("Session Service", content)
        self.assertIn("Database Service", content)
        
        # Verify data consistency patterns
        self.assertIn("## Data Consistency", content)
        self.assertIn("ACID", content)
        self.assertIn("TMF", content)
        self.assertIn("Saga", content)
        
        # Verify migration strategy
        self.assertIn("## Migration Strategy", content)
        self.assertIn("Strangler Fig", content)

if __name__ == "__main__":
    unittest.main()