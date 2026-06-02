#!/usr/bin/env python3
"""
Test suite to verify business logic extraction from TAL procedure mappings.

This test suite verifies that all acceptance criteria are met:
1. Business logic extraction document created with procedure-to-function mappings
2. Core transaction flows documented (debit, credit, transfer, balance inquiry)
3. Data entities and relationships identified from TAL procedures
"""

import os
import re
import json
from pathlib import Path

class TestBusinessLogicExtraction:
    def __init__(self):
        self.repo_root = Path(".")
        self.docs_path = self.repo_root / "docs"
        self.src_path = self.repo_root / "src"
        self.extraction_doc = self.docs_path / "business-logic-extraction.md"
        self.test_results = {
            "tests_passed": True,
            "test_output": [],
            "criteria_met": [],
            "criteria_failed": []
        }

    def log_test(self, test_name, passed, message):
        """Log test result"""
        status = "PASS" if passed else "FAIL"
        self.test_results["test_output"].append(f"{status}: {test_name} - {message}")
        if not passed:
            self.test_results["tests_passed"] = False
        print(f"{status}: {test_name} - {message}")

    def test_extraction_document_exists(self):
        """Test that business logic extraction document exists"""
        exists = self.extraction_doc.exists()
        self.log_test(
            "Document Existence",
            exists,
            f"Business logic extraction document {'found' if exists else 'not found'} at {self.extraction_doc}"
        )
        return exists

    def test_procedure_to_function_mappings(self):
        """Test that procedure-to-function mappings are documented"""
        if not self.extraction_doc.exists():
            self.log_test("Procedure Mappings", False, "Extraction document not found")
            return False

        content = self.extraction_doc.read_text()
        
        # Check for mapping table structure
        has_mapping_section = "## Procedure-to-Function Mappings" in content
        has_table_headers = "| TAL Procedure | Business Function | Module | Microservice Mapping |" in content
        
        # Check for core procedures from TAL files
        core_procedures = [
            "DEBIT_ACCOUNT", "CREDIT_ACCOUNT", "TRANSFER_FUNDS", "GET_ACCOUNT_BALANCE",
            "VERIFY_PIN", "PROCESS_CARD_INSERT", "PROCESS_PIN_ENTRY", "LOCK_ACCOUNT",
            "READ_ACCOUNT_RECORD", "UPDATE_ACCOUNT_RECORD", "WRITE_AUDIT_RECORD"
        ]
        
        mapped_procedures = []
        for proc in core_procedures:
            if proc in content:
                mapped_procedures.append(proc)
        
        all_mapped = len(mapped_procedures) == len(core_procedures)
        
        self.log_test(
            "Procedure Mappings",
            has_mapping_section and has_table_headers and all_mapped,
            f"Mapping section: {has_mapping_section}, Table headers: {has_table_headers}, "
            f"Procedures mapped: {len(mapped_procedures)}/{len(core_procedures)} "
            f"({', '.join(mapped_procedures)})"
        )
        
        return has_mapping_section and has_table_headers and all_mapped

    def test_core_transaction_flows(self):
        """Test that core transaction flows are documented"""
        if not self.extraction_doc.exists():
            self.log_test("Transaction Flows", False, "Extraction document not found")
            return False

        content = self.extraction_doc.read_text()
        
        # Check for transaction flow section
        has_flow_section = "## Core Transaction Flows" in content
        
        # Check for each required flow
        required_flows = {
            "Debit Transaction Flow": "### Debit Transaction Flow",
            "Credit Transaction Flow": "### Credit Transaction Flow", 
            "Transfer Transaction Flow": "### Transfer Transaction Flow",
            "Balance Inquiry Flow": "### Balance Inquiry Flow"
        }
        
        documented_flows = []
        for flow_name, flow_header in required_flows.items():
            if flow_header in content:
                documented_flows.append(flow_name)
        
        # Check for key flow elements
        has_validation = "Input Validation" in content
        has_transaction_boundary = "Transaction Boundary" in content or "TMF_TRANSACTION" in content
        has_business_rules = "Business Rule" in content or "amount <= account.available_bal" in content
        has_error_handling = "Error Handling" in content
        
        all_flows_documented = len(documented_flows) == len(required_flows)
        
        self.log_test(
            "Transaction Flows",
            has_flow_section and all_flows_documented and has_validation and has_transaction_boundary,
            f"Flow section: {has_flow_section}, Flows documented: {len(documented_flows)}/{len(required_flows)} "
            f"({', '.join(documented_flows)}), Validation: {has_validation}, "
            f"Transaction boundary: {has_transaction_boundary}, Business rules: {has_business_rules}"
        )
        
        return has_flow_section and all_flows_documented and has_validation and has_transaction_boundary

    def test_data_entities_and_relationships(self):
        """Test that data entities and relationships are identified"""
        if not self.extraction_doc.exists():
            self.log_test("Data Entities", False, "Extraction document not found")
            return False

        content = self.extraction_doc.read_text()
        
        # Check for data entities section
        has_entities_section = "## Data Entities and Relationships" in content
        
        # Check for core entities from TAL definitions
        required_entities = {
            "account_rec": "#### `account_rec`",
            "audit_rec": "#### `audit_rec`", 
            "session_rec": "#### `session_rec`",
            "card_data_msg": "#### `card_data_msg`",
            "pin_entry_msg": "#### `pin_entry_msg`"
        }
        
        documented_entities = []
        for entity_name, entity_header in required_entities.items():
            if entity_header in content:
                documented_entities.append(entity_name)
        
        # Check for relationships section
        has_relationships = "### Entity Relationships" in content
        has_relationship_diagrams = "←→" in content or "->" in content
        
        # Check for key fields from TAL structs
        has_account_fields = "acct_id" in content and "balance" in content and "pin_block" in content
        has_audit_fields = "txn_type" in content and "txn_amount" in content
        
        all_entities_documented = len(documented_entities) == len(required_entities)
        
        self.log_test(
            "Data Entities",
            has_entities_section and all_entities_documented and has_relationships and has_account_fields,
            f"Entities section: {has_entities_section}, Entities documented: {len(documented_entities)}/{len(required_entities)} "
            f"({', '.join(documented_entities)}), Relationships: {has_relationships}, "
            f"Account fields: {has_account_fields}, Audit fields: {has_audit_fields}"
        )
        
        return has_entities_section and all_entities_documented and has_relationships and has_account_fields

    def test_tal_source_consistency(self):
        """Test that mappings are consistent with actual TAL source code"""
        tal_files = list(self.src_path.glob("*.TAL"))
        
        if not tal_files:
            self.log_test("TAL Consistency", False, "No TAL source files found")
            return False
        
        # Read extraction document
        if not self.extraction_doc.exists():
            self.log_test("TAL Consistency", False, "Extraction document not found")
            return False
            
        extraction_content = self.extraction_doc.read_text()
        
        # Check key procedures exist in TAL files
        procedures_to_check = [
            ("DEBIT_ACCOUNT", "TRANSACT.TAL"),
            ("CREDIT_ACCOUNT", "TRANSACT.TAL"), 
            ("TRANSFER_FUNDS", "TRANSACT.TAL"),
            ("VERIFY_PIN", "TRANSACT.TAL"),
            ("PROCESS_CARD_INSERT", "CARDPIN.TAL"),
            ("LOCK_ACCOUNT", "CARDPIN.TAL")
        ]
        
        verified_procedures = []
        for proc_name, expected_file in procedures_to_check:
            tal_file_path = self.src_path / expected_file
            if tal_file_path.exists():
                tal_content = tal_file_path.read_text()
                if f"PROC {proc_name}" in tal_content:
                    verified_procedures.append(proc_name)
        
        # Check data structures exist in ATMDEF.TAL
        atmdef_path = self.src_path / "ATMDEF.TAL"
        structures_verified = False
        if atmdef_path.exists():
            atmdef_content = atmdef_path.read_text()
            required_structs = ["account_rec", "audit_rec", "session_rec"]
            found_structs = [s for s in required_structs if f"STRUCT {s}" in atmdef_content]
            structures_verified = len(found_structs) == len(required_structs)
        
        all_procedures_verified = len(verified_procedures) == len(procedures_to_check)
        
        self.log_test(
            "TAL Consistency",
            all_procedures_verified and structures_verified,
            f"Procedures verified: {len(verified_procedures)}/{len(procedures_to_check)} "
            f"({', '.join(verified_procedures)}), Structures verified: {structures_verified}"
        )
        
        return all_procedures_verified and structures_verified

    def test_microservice_mappings(self):
        """Test that microservice mappings are provided"""
        if not self.extraction_doc.exists():
            self.log_test("Microservice Mappings", False, "Extraction document not found")
            return False

        content = self.extraction_doc.read_text()
        
        # Check for microservice mapping columns in tables
        has_microservice_column = "Microservice Mapping" in content
        
        # Check for expected microservices
        expected_services = [
            "Transaction Service", "Account Service", "Authentication Service",
            "Session Service", "Audit Service", "API Gateway"
        ]
        
        mapped_services = []
        for service in expected_services:
            if service in content:
                mapped_services.append(service)
        
        # Check for service boundaries section
        has_service_boundaries = "## Service Boundaries" in content
        
        all_services_mapped = len(mapped_services) == len(expected_services)
        
        self.log_test(
            "Microservice Mappings",
            has_microservice_column and all_services_mapped and has_service_boundaries,
            f"Microservice column: {has_microservice_column}, Services mapped: {len(mapped_services)}/{len(expected_services)} "
            f"({', '.join(mapped_services)}), Service boundaries: {has_service_boundaries}"
        )
        
        return has_microservice_column and all_services_mapped and has_service_boundaries

    def test_business_rules_extraction(self):
        """Test that business rules are extracted from TAL code"""
        if not self.extraction_doc.exists():
            self.log_test("Business Rules", False, "Extraction document not found")
            return False

        content = self.extraction_doc.read_text()
        
        # Check for business rules section
        has_rules_section = "## Business Rules and Constraints" in content
        
        # Check for specific rules from TAL constants
        has_transaction_limits = "LIMIT_WITHDRAWAL_MAX" in content and "LIMIT_DEPOSIT_MAX" in content
        has_pin_rules = "MAX_PIN_ATTEMPTS" in content and "3" in content
        has_acid_pattern = "ACID" in content and "TMF" in content
        
        # Check for specific limit values
        has_withdrawal_limit = "$1,000" in content or "100000" in content
        has_deposit_limit = "$50,000" in content or "5000000" in content
        
        self.log_test(
            "Business Rules",
            has_rules_section and has_transaction_limits and has_pin_rules and has_withdrawal_limit,
            f"Rules section: {has_rules_section}, Transaction limits: {has_transaction_limits}, "
            f"PIN rules: {has_pin_rules}, ACID pattern: {has_acid_pattern}, "
            f"Withdrawal limit: {has_withdrawal_limit}, Deposit limit: {has_deposit_limit}"
        )
        
        return has_rules_section and has_transaction_limits and has_pin_rules and has_withdrawal_limit

    def run_all_tests(self):
        """Run all tests and return results"""
        print("Running Business Logic Extraction Verification Tests...")
        print("=" * 60)
        
        # Test 1: Document exists
        doc_exists = self.test_extraction_document_exists()
        
        if doc_exists:
            # Test 2: Procedure mappings
            mappings_ok = self.test_procedure_to_function_mappings()
            if mappings_ok:
                self.test_results["criteria_met"].append("Business logic extraction document created with procedure-to-function mappings")
            else:
                self.test_results["criteria_failed"].append("Procedure-to-function mappings incomplete or missing")
            
            # Test 3: Transaction flows
            flows_ok = self.test_core_transaction_flows()
            if flows_ok:
                self.test_results["criteria_met"].append("Core transaction flows documented (debit, credit, transfer, balance inquiry)")
            else:
                self.test_results["criteria_failed"].append("Core transaction flows documentation incomplete")
            
            # Test 4: Data entities
            entities_ok = self.test_data_entities_and_relationships()
            if entities_ok:
                self.test_results["criteria_met"].append("Data entities and relationships identified from TAL procedures")
            else:
                self.test_results["criteria_failed"].append("Data entities and relationships documentation incomplete")
            
            # Additional verification tests
            self.test_tal_source_consistency()
            self.test_microservice_mappings()
            self.test_business_rules_extraction()
        else:
            self.test_results["criteria_failed"].extend([
                "Business logic extraction document created with procedure-to-function mappings",
                "Core transaction flows documented (debit, credit, transfer, balance inquiry)",
                "Data entities and relationships identified from TAL procedures"
            ])
        
        print("=" * 60)
        print(f"Overall Result: {'PASS' if self.test_results['tests_passed'] else 'FAIL'}")
        print(f"Criteria Met: {len(self.test_results['criteria_met'])}")
        print(f"Criteria Failed: {len(self.test_results['criteria_failed'])}")
        
        return self.test_results

def main():
    """Main test runner"""
    tester = TestBusinessLogicExtraction()
    results = tester.run_all_tests()
    
    # Output results as JSON
    print("\nTest Results JSON:")
    print(json.dumps(results, indent=2))
    
    return 0 if results["tests_passed"] else 1

if __name__ == "__main__":
    exit(main())