#!/usr/bin/env python3
"""
Test suite to verify TAL business logic analysis acceptance criteria.

This test suite validates that all required deliverables have been created
and contain the expected content according to the acceptance criteria.
"""

import os
import re
import json
from pathlib import Path

class AcceptanceCriteriaVerifier:
    def __init__(self, workspace_root):
        self.workspace_root = Path(workspace_root)
        self.docs_dir = self.workspace_root / "docs"
        self.src_dir = self.workspace_root / "src"
        self.results = {
            "tests_passed": True,
            "test_output": [],
            "criteria_met": [],
            "criteria_failed": []
        }
    
    def log_test(self, test_name, passed, message):
        """Log test result and update overall status"""
        status = "PASS" if passed else "FAIL"
        self.results["test_output"].append(f"{status}: {test_name} - {message}")
        if not passed:
            self.results["tests_passed"] = False
    
    def verify_file_exists(self, file_path, description):
        """Verify a file exists and is not empty"""
        full_path = self.workspace_root / file_path
        exists = full_path.exists() and full_path.stat().st_size > 0
        self.log_test(f"File Existence: {file_path}", exists, 
                     f"{description} {'exists and has content' if exists else 'missing or empty'}")
        return exists
    
    def verify_transaction_flow_diagrams(self):
        """Verify transaction flow diagrams are created for all ATM operations"""
        file_path = "docs/transaction-flows.md"
        if not self.verify_file_exists(file_path, "Transaction flow diagrams"):
            self.results["criteria_failed"].append("Transaction flow diagrams created for all ATM operations")
            return False
        
        content = (self.workspace_root / file_path).read_text()
        
        # Check for required ATM operations
        required_flows = [
            "Card Insert Flow",
            "PIN Entry Flow", 
            "Withdrawal Flow",
            "Deposit Flow",
            "Transfer Flow",
            "Balance Inquiry Flow",
            "Session End Flow"
        ]
        
        missing_flows = []
        for flow in required_flows:
            if flow not in content:
                missing_flows.append(flow)
        
        # Check for mermaid diagrams
        mermaid_count = content.count("```mermaid")
        has_diagrams = mermaid_count >= 6  # At least 6 main transaction flows
        
        # Check for TMF transaction patterns
        has_tmf_patterns = "BEGINTRANSACTION" in content and "ENDTRANSACTION" in content
        
        all_flows_present = len(missing_flows) == 0
        
        self.log_test("Transaction Flows - All Operations", all_flows_present,
                     f"Missing flows: {missing_flows}" if missing_flows else "All required flows documented")
        
        self.log_test("Transaction Flows - Diagrams", has_diagrams,
                     f"Found {mermaid_count} mermaid diagrams" if has_diagrams else "Insufficient diagrams")
        
        self.log_test("Transaction Flows - TMF Patterns", has_tmf_patterns,
                     "TMF transaction patterns documented" if has_tmf_patterns else "TMF patterns missing")
        
        success = all_flows_present and has_diagrams and has_tmf_patterns
        if success:
            self.results["criteria_met"].append("Transaction flow diagrams created for all ATM operations")
        else:
            self.results["criteria_failed"].append("Transaction flow diagrams created for all ATM operations")
        
        return success
    
    def verify_data_structure_mappings(self):
        """Verify data structure mappings documented from ATMDEF.TAL"""
        file_path = "docs/data-structures.md"
        if not self.verify_file_exists(file_path, "Data structure mappings"):
            self.results["criteria_failed"].append("Data structure mappings documented from ATMDEF.TAL")
            return False
        
        content = (self.workspace_root / file_path).read_text()
        
        # Check for core data structures from ATMDEF.TAL
        required_structures = [
            "account_rec",
            "audit_rec", 
            "session_rec"
        ]
        
        # Check for message structures
        required_messages = [
            "atm_request_msg",
            "atm_reply_msg",
            "card_data_msg",
            "pin_entry_msg"
        ]
        
        # Check for business rules and constants
        required_constants = [
            "LIMIT_WITHDRAWAL_MAX",
            "LIMIT_DEPOSIT_MAX",
            "LIMIT_TRANSFER_MAX",
            "MAX_PIN_ATTEMPTS"
        ]
        
        missing_structures = [s for s in required_structures if s not in content]
        missing_messages = [m for m in required_messages if m not in content]
        missing_constants = [c for c in required_constants if c not in content]
        
        # Check for field mappings and sizes
        has_field_details = "80 bytes total" in content and "64 bytes total" in content
        has_fixed_precision = "FIXED(2)" in content and "scaled by 100" in content
        
        structures_complete = len(missing_structures) == 0
        messages_complete = len(missing_messages) == 0
        constants_complete = len(missing_constants) == 0
        
        self.log_test("Data Structures - Core Structures", structures_complete,
                     f"Missing: {missing_structures}" if missing_structures else "All core structures documented")
        
        self.log_test("Data Structures - Message Formats", messages_complete,
                     f"Missing: {missing_messages}" if missing_messages else "All message structures documented")
        
        self.log_test("Data Structures - Constants", constants_complete,
                     f"Missing: {missing_constants}" if missing_constants else "All business constants documented")
        
        self.log_test("Data Structures - Field Details", has_field_details,
                     "Field sizes and layouts documented" if has_field_details else "Missing field details")
        
        self.log_test("Data Structures - Precision Mapping", has_fixed_precision,
                     "FIXED(2) precision mapping documented" if has_fixed_precision else "Missing precision details")
        
        success = structures_complete and messages_complete and constants_complete and has_field_details and has_fixed_precision
        if success:
            self.results["criteria_met"].append("Data structure mappings documented from ATMDEF.TAL")
        else:
            self.results["criteria_failed"].append("Data structure mappings documented from ATMDEF.TAL")
        
        return success
    
    def verify_business_rules_extraction(self):
        """Verify business rules extracted from CARDPIN.TAL and TRANSACT.TAL"""
        file_path = "docs/business-rules.md"
        if not self.verify_file_exists(file_path, "Business rules documentation"):
            self.results["criteria_failed"].append("Business rules extracted from CARDPIN.TAL and TRANSACT.TAL")
            return False
        
        content = (self.workspace_root / file_path).read_text()
        
        # Check for transaction limits from TRANSACT.TAL
        transaction_rules = [
            "Withdrawal Limits",
            "Deposit Limits",
            "Transfer Limits"
        ]
        
        # Check for PIN rules from CARDPIN.TAL
        pin_rules = [
            "PIN Attempt Limits",
            "PIN Verification Process",
            "Account Locking Rules"
        ]
        
        # Check for session state rules
        session_rules = [
            "Session State Machine",
            "State Transition Rules",
            "Session Security Rules"
        ]
        
        # Check for specific business values
        business_values = [
            "$1,000.00",  # Withdrawal limit
            "$50,000.00", # Deposit limit
            "$25,000.00", # Transfer limit
            "3 attempts"  # PIN attempts
        ]
        
        missing_transaction_rules = [r for r in transaction_rules if r not in content]
        missing_pin_rules = [r for r in pin_rules if r not in content]
        missing_session_rules = [r for r in session_rules if r not in content]
        missing_values = [v for v in business_values if v not in content]
        
        # Check for TMF and error handling patterns
        has_tmf_rules = "TMF Transaction Rules" in content
        has_error_patterns = "Error Handling Rules" in content
        
        transaction_complete = len(missing_transaction_rules) == 0
        pin_complete = len(missing_pin_rules) == 0
        session_complete = len(missing_session_rules) == 0
        values_complete = len(missing_values) == 0
        
        self.log_test("Business Rules - Transaction Rules", transaction_complete,
                     f"Missing: {missing_transaction_rules}" if missing_transaction_rules else "All transaction rules documented")
        
        self.log_test("Business Rules - PIN Rules", pin_complete,
                     f"Missing: {missing_pin_rules}" if missing_pin_rules else "All PIN rules documented")
        
        self.log_test("Business Rules - Session Rules", session_complete,
                     f"Missing: {missing_session_rules}" if missing_session_rules else "All session rules documented")
        
        self.log_test("Business Rules - Business Values", values_complete,
                     f"Missing: {missing_values}" if missing_values else "All business values documented")
        
        self.log_test("Business Rules - TMF Rules", has_tmf_rules,
                     "TMF transaction rules documented" if has_tmf_rules else "TMF rules missing")
        
        self.log_test("Business Rules - Error Patterns", has_error_patterns,
                     "Error handling patterns documented" if has_error_patterns else "Error patterns missing")
        
        success = transaction_complete and pin_complete and session_complete and values_complete and has_tmf_rules and has_error_patterns
        if success:
            self.results["criteria_met"].append("Business rules extracted from CARDPIN.TAL and TRANSACT.TAL")
        else:
            self.results["criteria_failed"].append("Business rules extracted from CARDPIN.TAL and TRANSACT.TAL")
        
        return success
    
    def verify_error_handling_patterns(self):
        """Verify error handling patterns documented from all TAL modules"""
        # Check transaction flows for error patterns
        flows_file = self.workspace_root / "docs/transaction-flows.md"
        rules_file = self.workspace_root / "docs/business-rules.md"
        
        if not flows_file.exists() or not rules_file.exists():
            self.results["criteria_failed"].append("Error handling patterns documented from all TAL modules")
            return False
        
        flows_content = flows_file.read_text()
        rules_content = rules_file.read_text()
        
        # Check for error handling patterns in flows
        error_patterns_in_flows = [
            "Error Handling Patterns",
            "Transaction Rollback Pattern",
            "Validation Pattern",
            "Database Error Pattern"
        ]
        
        # Check for specific error codes
        error_codes = [
            "STATUS_ERR_INVALID_AMT",
            "STATUS_ERR_INSUFF_FUNDS", 
            "STATUS_ERR_LIMIT_EXCEED",
            "STATUS_ERR_PIN_FAIL",
            "STATUS_ERR_ACCT_LOCKED",
            "STATUS_ERR_TXN_ABORT"
        ]
        
        # Check for TMF error handling
        tmf_error_handling = [
            "ABORTTRANSACTION",
            "LOG_TXN_ABORT",
            "rollback"
        ]
        
        combined_content = flows_content + rules_content
        
        missing_patterns = [p for p in error_patterns_in_flows if p not in flows_content]
        missing_codes = [c for c in error_codes if c not in combined_content]
        missing_tmf = [t for t in tmf_error_handling if t not in combined_content]
        
        patterns_complete = len(missing_patterns) == 0
        codes_complete = len(missing_codes) == 0
        tmf_complete = len(missing_tmf) == 0
        
        self.log_test("Error Handling - Patterns", patterns_complete,
                     f"Missing: {missing_patterns}" if missing_patterns else "All error patterns documented")
        
        self.log_test("Error Handling - Status Codes", codes_complete,
                     f"Missing: {missing_codes}" if missing_codes else "All error codes documented")
        
        self.log_test("Error Handling - TMF Handling", tmf_complete,
                     f"Missing: {missing_tmf}" if missing_tmf else "TMF error handling documented")
        
        success = patterns_complete and codes_complete and tmf_complete
        if success:
            self.results["criteria_met"].append("Error handling patterns documented from all TAL modules")
        else:
            self.results["criteria_failed"].append("Error handling patterns documented from all TAL modules")
        
        return success
    
    def verify_functional_specifications_format(self):
        """Verify functional specifications created in markdown format"""
        required_files = [
            "docs/transaction-flows.md",
            "docs/data-structures.md", 
            "docs/business-rules.md",
            "docs/business-logic-analysis.md"
        ]
        
        all_files_exist = True
        markdown_formatted = True
        
        for file_path in required_files:
            if not self.verify_file_exists(file_path, f"Markdown specification: {file_path}"):
                all_files_exist = False
                continue
            
            content = (self.workspace_root / file_path).read_text()
            
            # Check for markdown formatting
            has_headers = content.count('#') >= 3  # Multiple header levels
            has_code_blocks = '```' in content     # Code blocks
            has_structure = len(content.split('\n')) >= 50  # Substantial content
            
            if not (has_headers and has_code_blocks and has_structure):
                markdown_formatted = False
                self.log_test(f"Markdown Format - {file_path}", False,
                             "Insufficient markdown formatting")
            else:
                self.log_test(f"Markdown Format - {file_path}", True,
                             "Properly formatted markdown")
        
        # Check for comprehensive analysis file
        analysis_file = self.workspace_root / "docs/business-logic-analysis.md"
        has_analysis = False
        if analysis_file.exists():
            analysis_content = analysis_file.read_text()
            analysis_sections = [
                "System Overview",
                "Core Components", 
                "Business Logic Modules",
                "Key Findings"
            ]
            missing_sections = [s for s in analysis_sections if s not in analysis_content]
            has_analysis = len(missing_sections) == 0
            
            self.log_test("Functional Specs - Analysis Completeness", has_analysis,
                         f"Missing sections: {missing_sections}" if missing_sections else "Complete analysis")
        
        success = all_files_exist and markdown_formatted and has_analysis
        if success:
            self.results["criteria_met"].append("Functional specifications created in markdown format")
        else:
            self.results["criteria_failed"].append("Functional specifications created in markdown format")
        
        return success
    
    def verify_tal_source_analysis(self):
        """Verify that TAL source files were properly analyzed"""
        tal_files = [
            "src/ATMDEF.TAL",
            "src/CARDPIN.TAL",
            "src/TRANSACT.TAL"
        ]
        
        all_sources_exist = True
        for tal_file in tal_files:
            if not self.verify_file_exists(tal_file, f"TAL source: {tal_file}"):
                all_sources_exist = False
        
        if not all_sources_exist:
            return False
        
        # Verify that documentation references the TAL files
        docs_files = [
            "docs/transaction-flows.md",
            "docs/data-structures.md",
            "docs/business-rules.md"
        ]
        
        references_found = False
        for doc_file in docs_files:
            if (self.workspace_root / doc_file).exists():
                content = (self.workspace_root / doc_file).read_text()
                if any(tal in content for tal in ["ATMDEF.TAL", "CARDPIN.TAL", "TRANSACT.TAL"]):
                    references_found = True
                    break
        
        self.log_test("TAL Analysis - Source References", references_found,
                     "Documentation references TAL source files" if references_found else "No TAL source references found")
        
        return all_sources_exist and references_found
    
    def run_all_tests(self):
        """Run all acceptance criteria verification tests"""
        print("Running TAL Business Logic Analysis Acceptance Criteria Tests...")
        print("=" * 70)
        
        # Test each acceptance criterion
        self.verify_transaction_flow_diagrams()
        self.verify_data_structure_mappings()
        self.verify_business_rules_extraction()
        self.verify_error_handling_patterns()
        self.verify_functional_specifications_format()
        self.verify_tal_source_analysis()
        
        # Generate summary
        total_criteria = 5  # Number of main acceptance criteria
        met_count = len(self.results["criteria_met"])
        failed_count = len(self.results["criteria_failed"])
        
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        
        for output in self.results["test_output"]:
            print(output)
        
        print(f"\nACCEPTANCE CRITERIA SUMMARY:")
        print(f"✓ Met: {met_count}")
        print(f"✗ Failed: {failed_count}")
        print(f"Overall: {'PASS' if self.results['tests_passed'] else 'FAIL'}")
        
        if self.results["criteria_met"]:
            print(f"\n✓ CRITERIA MET:")
            for criterion in self.results["criteria_met"]:
                print(f"  - {criterion}")
        
        if self.results["criteria_failed"]:
            print(f"\n✗ CRITERIA FAILED:")
            for criterion in self.results["criteria_failed"]:
                print(f"  - {criterion}")
        
        return self.results

def main():
    """Main test execution"""
    workspace_root = os.getcwd()
    verifier = AcceptanceCriteriaVerifier(workspace_root)
    results = verifier.run_all_tests()
    
    # Output JSON results
    print(f"\nJSON RESULTS:")
    print(json.dumps(results, indent=2))
    
    # Exit with appropriate code
    exit(0 if results["tests_passed"] else 1)

if __name__ == "__main__":
    main()