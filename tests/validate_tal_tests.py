#!/usr/bin/env python3
"""
Validate TAL test suite structure and completeness.
Since we don't have a TAL compiler, this validates the test structure.
"""

import re
from pathlib import Path

def validate_tal_test_suite():
    """Validate the TAL test suite structure"""
    test_file = Path("tests/test_service_boundaries.tal")
    
    if not test_file.exists():
        print("❌ TAL test suite not found")
        return False
    
    content = test_file.read_text()
    
    # Check for required test procedures
    required_tests = [
        "TEST_ACCOUNT_SERVICE_BOUNDARY",
        "TEST_TRANSACTION_SERVICE_BOUNDARY", 
        "TEST_SESSION_SERVICE_BOUNDARY",
        "TEST_AUDIT_SERVICE_BOUNDARY",
        "TEST_HARDWARE_SERVICE_BOUNDARY",
        "TEST_API_CONTRACT_DEFINITIONS",
        "TEST_DATA_FLOW_PATTERNS",
        "RUN_ALL_BOUNDARY_TESTS"
    ]
    
    tests_found = 0
    for test in required_tests:
        if f"PROC {test}" in content:
            tests_found += 1
            print(f"  ✓ Found test: {test}")
        else:
            print(f"  ✗ Missing test: {test}")
    
    # Check for data structures
    required_structures = [
        "service_boundary",
        "api_contract", 
        "data_flow"
    ]
    
    structures_found = 0
    for struct in required_structures:
        if f"STRUCT {struct}" in content:
            structures_found += 1
            print(f"  ✓ Found structure: {struct}")
        else:
            print(f"  ✗ Missing structure: {struct}")
    
    # Check for TAL syntax elements
    tal_elements = [
        r"\?SECTION",
        r"\?SOURCE",
        r"STRUCT.*BEGIN.*END",
        r"PROC.*PUBLIC",
        r"CALL.*MOVL",
        r"CALL.*LOG_INFO"
    ]
    
    syntax_valid = 0
    for element in tal_elements:
        if re.search(element, content, re.DOTALL):
            syntax_valid += 1
            print(f"  ✓ Found TAL syntax: {element}")
        else:
            print(f"  ✗ Missing TAL syntax: {element}")
    
    print(f"\nTAL Test Suite Validation:")
    print(f"  Tests found: {tests_found}/{len(required_tests)}")
    print(f"  Structures found: {structures_found}/{len(required_structures)}")
    print(f"  TAL syntax elements: {syntax_valid}/{len(tal_elements)}")
    
    return (tests_found >= 7 and structures_found >= 3 and syntax_valid >= 5)

def main():
    print("=== TAL Test Suite Validation ===")
    
    if validate_tal_test_suite():
        print("✅ TAL test suite structure is valid")
        return True
    else:
        print("❌ TAL test suite structure has issues")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)