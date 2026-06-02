#!/usr/bin/env python3
"""
Final comprehensive verification of all acceptance criteria.
"""

import json
from pathlib import Path

def final_verification():
    """Perform final verification of all acceptance criteria"""
    results = {
        "tests_passed": True,
        "test_output": [],
        "criteria_met": [],
        "criteria_failed": []
    }
    
    # Criterion 1: Business logic extraction document created with procedure-to-function mappings
    doc_path = Path("docs/business-logic-extraction.md")
    if doc_path.exists():
        content = doc_path.read_text()
        
        # Check for comprehensive procedure mappings
        has_mapping_tables = content.count("| TAL Procedure | Business Function | Module | Microservice Mapping |") >= 5
        has_core_procedures = all(proc in content for proc in [
            "DEBIT_ACCOUNT", "CREDIT_ACCOUNT", "TRANSFER_FUNDS", "GET_ACCOUNT_BALANCE", "VERIFY_PIN"
        ])
        has_microservice_mappings = all(service in content for service in [
            "Transaction Service", "Account Service", "Authentication Service"
        ])
        
        if has_mapping_tables and has_core_procedures and has_microservice_mappings:
            results["criteria_met"].append("Business logic extraction document created with procedure-to-function mappings")
            results["test_output"].append("PASS: Comprehensive procedure-to-function mappings documented")
        else:
            results["criteria_failed"].append("Business logic extraction document created with procedure-to-function mappings")
            results["test_output"].append("FAIL: Procedure-to-function mappings incomplete")
            results["tests_passed"] = False
    else:
        results["criteria_failed"].append("Business logic extraction document created with procedure-to-function mappings")
        results["test_output"].append("FAIL: Business logic extraction document not found")
        results["tests_passed"] = False
    
    # Criterion 2: Core transaction flows documented (debit, credit, transfer, balance inquiry)
    if doc_path.exists():
        required_flows = [
            "### Debit Transaction Flow",
            "### Credit Transaction Flow", 
            "### Transfer Transaction Flow",
            "### Balance Inquiry Flow"
        ]
        
        flows_documented = all(flow in content for flow in required_flows)
        has_flow_details = all(detail in content for detail in [
            "Input Validation", "Transaction Boundary", "Business Rule", "Error Handling"
        ])
        has_acid_pattern = "TMF_TRANSACTION" in content and "COMMIT" in content and "ABORT" in content
        
        if flows_documented and has_flow_details and has_acid_pattern:
            results["criteria_met"].append("Core transaction flows documented (debit, credit, transfer, balance inquiry)")
            results["test_output"].append("PASS: All core transaction flows documented with ACID patterns")
        else:
            results["criteria_failed"].append("Core transaction flows documented (debit, credit, transfer, balance inquiry)")
            results["test_output"].append("FAIL: Core transaction flows documentation incomplete")
            results["tests_passed"] = False
    
    # Criterion 3: Data entities and relationships identified from TAL procedures
    if doc_path.exists():
        required_entities = [
            "#### `account_rec`", "#### `audit_rec`", "#### `session_rec`",
            "#### `card_data_msg`", "#### `pin_entry_msg`"
        ]
        
        entities_documented = all(entity in content for entity in required_entities)
        has_relationships = "### Entity Relationships" in content and "←→" in content
        has_entity_details = all(field in content for field in [
            "acct_id", "balance", "available_bal", "pin_block", "txn_type", "txn_amount"
        ])
        
        if entities_documented and has_relationships and has_entity_details:
            results["criteria_met"].append("Data entities and relationships identified from TAL procedures")
            results["test_output"].append("PASS: Complete data entities and relationships documented")
        else:
            results["criteria_failed"].append("Data entities and relationships identified from TAL procedures")
            results["test_output"].append("FAIL: Data entities and relationships documentation incomplete")
            results["tests_passed"] = False
    
    # Additional verification: TAL source consistency
    tal_files = list(Path("src").glob("*.TAL"))
    if tal_files:
        # Verify key procedures exist in source
        transact_path = Path("src/TRANSACT.TAL")
        cardpin_path = Path("src/CARDPIN.TAL")
        atmdef_path = Path("src/ATMDEF.TAL")
        
        source_consistent = True
        if transact_path.exists():
            transact_content = transact_path.read_text()
            if not all(proc in transact_content for proc in ["PROC DEBIT_ACCOUNT", "PROC CREDIT_ACCOUNT", "PROC TRANSFER_FUNDS"]):
                source_consistent = False
        
        if cardpin_path.exists():
            cardpin_content = cardpin_path.read_text()
            if not all(proc in cardpin_content for proc in ["PROC PROCESS_CARD_INSERT", "PROC LOCK_ACCOUNT"]):
                source_consistent = False
        
        if atmdef_path.exists():
            atmdef_content = atmdef_path.read_text()
            if not all(struct in atmdef_content for struct in ["STRUCT account_rec", "STRUCT audit_rec"]):
                source_consistent = False
        
        if source_consistent:
            results["test_output"].append("PASS: TAL source code consistency verified")
        else:
            results["test_output"].append("WARN: TAL source code inconsistencies detected")
    
    # Summary
    total_criteria = 3
    met_criteria = len(results["criteria_met"])
    
    results["test_output"].append(f"SUMMARY: {met_criteria}/{total_criteria} acceptance criteria met")
    
    return results

if __name__ == "__main__":
    results = final_verification()
    
    print("Final Verification Results:")
    print("=" * 50)
    for output in results["test_output"]:
        print(output)
    
    print("\nCriteria Met:")
    for criterion in results["criteria_met"]:
        print(f"  ✓ {criterion}")
    
    if results["criteria_failed"]:
        print("\nCriteria Failed:")
        for criterion in results["criteria_failed"]:
            print(f"  ✗ {criterion}")
    
    print(f"\nOverall Result: {'PASS' if results['tests_passed'] else 'FAIL'}")
    
    # Output JSON for verification agent
    print("\nJSON Results:")
    print(json.dumps(results, indent=2))
    
    exit(0 if results["tests_passed"] else 1)