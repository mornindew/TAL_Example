#!/usr/bin/env python3
"""
Test script to verify that hardcoded PINs and credentials have been properly
removed from README.md according to the acceptance criteria.
"""

import re
import sys
import os

def test_pin_placeholder_patterns():
    """Test that all PIN values are replaced with secure placeholder patterns."""
    print("Testing PIN placeholder patterns...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Check for hardcoded numeric PINs (4-digit patterns that look like PINs)
    hardcoded_pin_pattern = r'\b\d{4}\b'
    hardcoded_pins = re.findall(hardcoded_pin_pattern, content)
    
    # Filter out legitimate numbers (like years, amounts, etc.)
    # Look specifically in the account table context
    account_table_section = re.search(r'\| Account key.*?\n\n', content, re.DOTALL)
    if account_table_section:
        account_table_text = account_table_section.group(0)
        potential_pins_in_table = re.findall(hardcoded_pin_pattern, account_table_text)
        # Filter out account numbers and amounts
        actual_pins = [pin for pin in potential_pins_in_table 
                      if not (pin.startswith('ACC-') or pin in ['4820', '1004', '2081', '5530', '1000', '50000', '25000'])]
    else:
        actual_pins = []
    
    # Check for secure placeholder patterns
    secure_placeholder_pattern = r'\[SECURE_PIN_[A-Z0-9_]+\]'
    secure_placeholders = re.findall(secure_placeholder_pattern, content)
    
    print(f"  Found {len(actual_pins)} hardcoded PINs: {actual_pins}")
    print(f"  Found {len(secure_placeholders)} secure placeholders: {secure_placeholders}")
    
    # Verify we have the expected secure placeholders
    expected_placeholders = ['[SECURE_PIN_DEMO1]', '[SECURE_PIN_DEMO2]', '[SECURE_PIN_DEMO3]']
    missing_placeholders = [p for p in expected_placeholders if p not in secure_placeholders]
    
    success = len(actual_pins) == 0 and len(missing_placeholders) == 0
    
    if success:
        print("  ✓ PASS: All PIN values replaced with secure placeholder patterns")
    else:
        if actual_pins:
            print(f"  ✗ FAIL: Found hardcoded PINs: {actual_pins}")
        if missing_placeholders:
            print(f"  ✗ FAIL: Missing expected placeholders: {missing_placeholders}")
    
    return success

def test_account_table_security():
    """Test that the account table has been updated with secure placeholder values."""
    print("Testing account table security...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Find the account table
    account_table_pattern = r'\| Account key.*?\n(?:\|.*?\n)*'
    account_table_match = re.search(account_table_pattern, content, re.MULTILINE)
    
    if not account_table_match:
        print("  ✗ FAIL: Could not find account table")
        return False
    
    account_table = account_table_match.group(0)
    print(f"  Found account table with {len(account_table.split('|'))} columns")
    
    # Check that all account rows contain secure placeholders instead of hardcoded PINs
    account_rows = [line for line in account_table.split('\n') if line.strip().startswith('| `ACC-')]
    
    secure_rows = 0
    insecure_rows = []
    
    for row in account_rows:
        if '[SECURE_PIN_' in row and ']' in row:
            secure_rows += 1
        else:
            # Check if it contains what looks like a hardcoded PIN
            if re.search(r'\|\s*\d{4}\s*\|', row):
                insecure_rows.append(row.strip())
    
    print(f"  Found {len(account_rows)} account rows")
    print(f"  {secure_rows} rows have secure placeholders")
    print(f"  {len(insecure_rows)} rows appear insecure: {insecure_rows}")
    
    success = len(insecure_rows) == 0 and secure_rows >= 3
    
    if success:
        print("  ✓ PASS: Account table updated with secure placeholder values")
    else:
        print("  ✗ FAIL: Account table contains insecure values or missing secure placeholders")
    
    return success

def test_dynamic_test_data_documentation():
    """Test that documentation for dynamic test data generation procedures has been added."""
    print("Testing dynamic test data generation documentation...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Check for key documentation sections
    required_sections = [
        'Dynamic test data generation procedures',
        'Runtime PIN generation',
        'Secure test environment',
        'Test data isolation',
        'PIN rotation'
    ]
    
    found_sections = []
    missing_sections = []
    
    for section in required_sections:
        if section in content:
            found_sections.append(section)
        else:
            missing_sections.append(section)
    
    # Check for code examples
    code_example_pattern = r'```tal.*?```'
    code_examples = re.findall(code_example_pattern, content, re.DOTALL)
    tal_examples = [ex for ex in code_examples if 'GENERATE_RANDOM_PIN' in ex or 'CREATE_TEST_ACCOUNT' in ex]
    
    print(f"  Found {len(found_sections)}/{len(required_sections)} required documentation sections")
    print(f"  Found sections: {found_sections}")
    if missing_sections:
        print(f"  Missing sections: {missing_sections}")
    
    print(f"  Found {len(tal_examples)} TAL code examples for test data generation")
    
    # Check for security notice
    security_notice_present = '⚠️ Security Notice' in content or 'Security Notice' in content
    
    success = (len(missing_sections) == 0 and 
              len(tal_examples) > 0 and 
              security_notice_present)
    
    if success:
        print("  ✓ PASS: Documentation added for dynamic test data generation procedures")
    else:
        print("  ✗ FAIL: Missing or incomplete dynamic test data generation documentation")
        if missing_sections:
            print(f"    Missing sections: {missing_sections}")
        if len(tal_examples) == 0:
            print("    Missing TAL code examples")
        if not security_notice_present:
            print("    Missing security notice")
    
    return success

def test_no_other_hardcoded_credentials():
    """Test that no other hardcoded credentials exist in the README."""
    print("Testing for other hardcoded credentials...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Patterns that might indicate hardcoded credentials
    suspicious_patterns = [
        r'password\s*[:=]\s*["\']?[^"\'\s]+["\']?',
        r'secret\s*[:=]\s*["\']?[^"\'\s]+["\']?',
        r'key\s*[:=]\s*["\']?[^"\'\s]+["\']?',
        r'token\s*[:=]\s*["\']?[^"\'\s]+["\']?',
        r'api_key\s*[:=]\s*["\']?[^"\'\s]+["\']?',
    ]
    
    found_credentials = []
    for pattern in suspicious_patterns:
        matches = re.findall(pattern, content, re.IGNORECASE)
        found_credentials.extend(matches)
    
    # Filter out false positives (documentation references, etc.)
    actual_credentials = [cred for cred in found_credentials 
                         if not any(word in cred.lower() for word in ['example', 'placeholder', 'your_', 'xxx'])]
    
    print(f"  Scanned for {len(suspicious_patterns)} credential patterns")
    print(f"  Found {len(actual_credentials)} potential hardcoded credentials: {actual_credentials}")
    
    success = len(actual_credentials) == 0
    
    if success:
        print("  ✓ PASS: No other hardcoded credentials found")
    else:
        print(f"  ✗ FAIL: Found potential hardcoded credentials: {actual_credentials}")
    
    return success

def main():
    """Run all security compliance tests."""
    print("=" * 60)
    print("SECURITY COMPLIANCE VERIFICATION")
    print("Testing removal of hardcoded PINs and credentials from README.md")
    print("=" * 60)
    
    if not os.path.exists('README.md'):
        print("✗ FAIL: README.md not found")
        return False
    
    tests = [
        test_pin_placeholder_patterns,
        test_account_table_security,
        test_dynamic_test_data_documentation,
        test_no_other_hardcoded_credentials
    ]
    
    results = []
    for test in tests:
        print()
        result = test()
        results.append(result)
    
    print()
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Tests passed: {passed}/{total}")
    
    if all(results):
        print("✓ ALL TESTS PASSED - Security compliance verified")
        return True
    else:
        print("✗ SOME TESTS FAILED - Security compliance issues detected")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)