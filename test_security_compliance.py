#!/usr/bin/env python3
"""
Test suite to verify that hardcoded credentials have been removed from documentation
and proper security requirements are documented.
"""

import re
import sys
import os

def read_readme():
    """Read the README.md file"""
    try:
        with open('README.md', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print("ERROR: README.md not found")
        return None

def test_no_hardcoded_pins():
    """Test that no hardcoded PINs are present in the demo account table"""
    content = read_readme()
    if content is None:
        return False, "README.md not found"
    
    # Look for the demo account table section
    demo_section_match = re.search(r'## Demo account data.*?(?=^## |\Z)', content, re.DOTALL | re.MULTILINE)
    if not demo_section_match:
        return False, "Demo account data section not found"
    
    demo_section = demo_section_match.group(0)
    
    # Check specifically for PIN column values that are not [GENERATED]
    # Look for table rows and extract PIN column (5th column)
    table_rows = re.findall(r'\|[^|]+\|[^|]+\|[^|]+\|[^|]+\|([^|]+)\|', demo_section)
    
    for pin_value in table_rows:
        pin_value = pin_value.strip()
        # Skip header row and separator row
        if pin_value.lower() == 'pin' or pin_value == '---':
            continue
        # Check if PIN is not a placeholder
        if pin_value != '[GENERATED]' and re.match(r'\d{4}', pin_value):
            return False, f"Found hardcoded PIN: {pin_value}"
    
    # Also check for obvious PIN patterns anywhere in the demo section
    obvious_patterns = ['1234', '0000', '1111', '2222', '3333', '4444', '5555', '6666', '7777', '8888', '9999']
    for pattern in obvious_patterns:
        # Make sure it's not part of an account number
        if re.search(rf'\b{pattern}\b(?!.*ACC-)', demo_section):
            return False, f"Found obvious PIN pattern: {pattern}"
    
    return True, "No hardcoded PINs found in demo account table"

def test_placeholder_values_documented():
    """Test that placeholder values or credential generation instructions are documented"""
    content = read_readme()
    if content is None:
        return False, "README.md not found"
    
    # Look for placeholder indicators
    placeholder_indicators = [
        '[GENERATED]',
        'generated during database setup',
        'PIN generation utility',
        'SETUPDB.TAL'
    ]
    
    found_indicators = []
    for indicator in placeholder_indicators:
        if indicator in content:
            found_indicators.append(indicator)
    
    if not found_indicators:
        return False, "No placeholder values or generation instructions found"
    
    # Check specifically in the demo account table for [GENERATED]
    demo_section_match = re.search(r'## Demo account data.*?(?=^## |\Z)', content, re.DOTALL | re.MULTILINE)
    if demo_section_match:
        demo_section = demo_section_match.group(0)
        if '[GENERATED]' in demo_section:
            return True, f"Placeholder values documented: {found_indicators}"
    
    return True, f"Credential generation instructions documented: {found_indicators}"

def test_security_requirements_documented():
    """Test that security requirements are documented for production deployment"""
    content = read_readme()
    if content is None:
        return False, "README.md not found"
    
    # Look for security requirements section - it goes to end of file
    security_section_match = re.search(r'## Security requirements.*', content, re.DOTALL)
    if not security_section_match:
        return False, "Security requirements section not found"
    
    security_section = security_section_match.group(0)
    
    # Check for key security topics with exact phrases from the document
    required_topics = {
        'PIN Security and HSM Integration': ['PIN Security and HSM Integration', 'HSM call', 'EPP/HSM'],
        'Credential management': ['Credential management', 'cryptographically secure', 'salted hashes'],
        'PCI-DSS compliance': ['PCI-DSS compliance', 'key management', 'encryption at rest'],
        'Infrastructure Security': ['Infrastructure Security', 'Dual-node failover', 'Enscribe mirroring'],
        'Financial Data Integrity': ['Financial Data Integrity', 'FIXED(2) arithmetic', 'Audit logging']
    }
    
    documented_topics = []
    missing_topics = []
    
    for topic, keywords in required_topics.items():
        if any(keyword in security_section for keyword in keywords):
            documented_topics.append(topic)
        else:
            missing_topics.append(topic)
    
    if missing_topics:
        return False, f"Missing security topics: {missing_topics}"
    
    return True, f"All security requirements documented: {documented_topics}"

def test_no_plaintext_credentials():
    """Test that no plaintext credentials are visible anywhere in the documentation"""
    content = read_readme()
    if content is None:
        return False, "README.md not found"
    
    # Look for common credential patterns, but exclude account numbers and placeholders
    credential_patterns = [
        r'pin\s*[:=]\s*\d{4}',  # pin: 1234 or pin = 1234
        r'password\s*[:=]\s*\w+',  # password: something
        r'secret\s*[:=]\s*\w+',   # secret: something
    ]
    
    found_credentials = []
    for pattern in credential_patterns:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            found_credentials.extend(matches)
    
    if found_credentials:
        return False, f"Found potential plaintext credentials: {found_credentials}"
    
    return True, "No plaintext credentials found"

def test_demo_table_structure():
    """Test that the demo account table has proper structure with placeholder PINs"""
    content = read_readme()
    if content is None:
        return False, "README.md not found"
    
    # Look for the demo account table
    demo_section_match = re.search(r'## Demo account data.*?(?=^## |\Z)', content, re.DOTALL | re.MULTILINE)
    if not demo_section_match:
        return False, "Demo account data section not found"
    
    demo_section = demo_section_match.group(0)
    
    # Check that all PIN entries are [GENERATED]
    pin_entries = re.findall(r'\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|\s*([^|]+?)\s*\|', demo_section)
    
    actual_pin_entries = []
    for entry in pin_entries:
        entry = entry.strip()
        if entry.lower() != 'pin' and entry != '---':  # Skip header and separator
            actual_pin_entries.append(entry)
    
    # All PIN entries should be [GENERATED]
    non_placeholder_pins = [pin for pin in actual_pin_entries if pin != '[GENERATED]']
    
    if non_placeholder_pins:
        return False, f"Found non-placeholder PIN entries: {non_placeholder_pins}"
    
    return True, f"All PIN entries are placeholders: {actual_pin_entries}"

def test_security_note_present():
    """Test that there's a note about PIN security in the demo section"""
    content = read_readme()
    if content is None:
        return False, "README.md not found"
    
    # Look for the demo account section and check for security note
    demo_section_match = re.search(r'## Demo account data.*?(?=^## |\Z)', content, re.DOTALL | re.MULTILINE)
    if not demo_section_match:
        return False, "Demo account data section not found"
    
    demo_section = demo_section_match.group(0)
    
    # Check for security-related notes
    security_notes = [
        'PINs are generated during database setup',
        'stored securely',
        'PIN generation utility'
    ]
    
    found_notes = []
    for note in security_notes:
        if note in demo_section:
            found_notes.append(note)
    
    if not found_notes:
        return False, "No security notes found in demo account section"
    
    return True, f"Security notes present: {found_notes}"

def run_all_tests():
    """Run all security compliance tests"""
    tests = [
        ("No hardcoded PINs in demo table", test_no_hardcoded_pins),
        ("Demo table has placeholder PINs", test_demo_table_structure),
        ("Security note in demo section", test_security_note_present),
        ("Placeholder values documented", test_placeholder_values_documented),
        ("Security requirements documented", test_security_requirements_documented),
        ("No plaintext credentials", test_no_plaintext_credentials),
    ]
    
    results = []
    all_passed = True
    
    print("Running security compliance tests...\n")
    
    for test_name, test_func in tests:
        try:
            passed, message = test_func()
            status = "PASS" if passed else "FAIL"
            print(f"[{status}] {test_name}: {message}")
            results.append({
                'name': test_name,
                'passed': passed,
                'message': message
            })
            if not passed:
                all_passed = False
        except Exception as e:
            print(f"[ERROR] {test_name}: {str(e)}")
            results.append({
                'name': test_name,
                'passed': False,
                'message': f"Test error: {str(e)}"
            })
            all_passed = False
    
    print(f"\nOverall result: {'PASS' if all_passed else 'FAIL'}")
    return all_passed, results

if __name__ == "__main__":
    success, test_results = run_all_tests()
    sys.exit(0 if success else 1)