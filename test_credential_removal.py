#!/usr/bin/env python3
"""
Test script to verify that hardcoded credentials have been removed from documentation
and replaced with secure placeholders and guidelines.
"""

import re
import os
import sys

def test_hardcoded_pins_removed():
    """Test that all hardcoded PIN values (1234, 5678, 9999) are removed"""
    print("Testing: Hardcoded PIN values removed...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Check for specific hardcoded PINs
    hardcoded_pins = ['1234', '5678', '9999']
    found_pins = []
    
    for pin in hardcoded_pins:
        if pin in content:
            found_pins.append(pin)
    
    if found_pins:
        print(f"❌ FAIL: Found hardcoded PINs: {found_pins}")
        return False
    else:
        print("✅ PASS: No hardcoded PINs found")
        return True

def test_placeholder_format():
    """Test that account credentials use placeholder format (XXXX)"""
    print("Testing: Placeholder format used...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Look for the demo account table
    table_section = re.search(r'\| Account key.*?\n(?:\|.*?\n)*', content, re.MULTILINE)
    
    if not table_section:
        print("❌ FAIL: Could not find demo account table")
        return False
    
    table_content = table_section.group(0)
    
    # Check that PIN column contains XXXX placeholders
    pin_entries = re.findall(r'\| XXXX \|', table_content)
    
    if len(pin_entries) >= 3:  # Should have at least 3 accounts with XXXX
        print("✅ PASS: PIN placeholders (XXXX) found in demo table")
        return True
    else:
        print(f"❌ FAIL: Expected XXXX placeholders, found {len(pin_entries)} entries")
        return False

def test_security_notice():
    """Test that security notice is added explaining credential generation process"""
    print("Testing: Security notice present...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Look for security notice
    security_patterns = [
        r'⚠️ SECURITY NOTICE',
        r'PIN values.*placeholders',
        r'cryptographically secure',
        r'Never use.*predictable.*PIN'
    ]
    
    found_patterns = []
    for pattern in security_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            found_patterns.append(pattern)
    
    if len(found_patterns) >= 3:
        print("✅ PASS: Security notice with credential generation guidance found")
        return True
    else:
        print(f"❌ FAIL: Security notice incomplete. Found {len(found_patterns)}/4 expected patterns")
        return False

def test_secure_credential_guidelines():
    """Test that documentation includes secure credential management guidelines"""
    print("Testing: Secure credential management guidelines...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Look for credential management guidelines
    guideline_patterns = [
        r'Credential management',
        r'generated using secure methods',
        r'rotated regularly',
        r'Never use default.*sequential.*predictable',
        r'credential lifecycle management',
        r'secure generation.*distribution.*storage.*revocation'
    ]
    
    found_guidelines = []
    for pattern in guideline_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            found_guidelines.append(pattern)
    
    if len(found_guidelines) >= 4:
        print("✅ PASS: Comprehensive credential management guidelines found")
        return True
    else:
        print(f"❌ FAIL: Credential management guidelines incomplete. Found {len(found_guidelines)}/6 expected patterns")
        return False

def test_no_other_hardcoded_credentials():
    """Test that no other hardcoded credentials exist in the documentation"""
    print("Testing: No other hardcoded credentials...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Look for patterns that might indicate hardcoded credentials
    suspicious_patterns = [
        r'password.*[:\s]+[a-zA-Z0-9]{4,}',
        r'pin.*[:\s]+\d{4,}',
        r'secret.*[:\s]+[a-zA-Z0-9]{4,}',
        r'key.*[:\s]+[a-zA-Z0-9]{8,}'
    ]
    
    found_suspicious = []
    for pattern in suspicious_patterns:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            found_suspicious.extend(matches)
    
    if found_suspicious:
        print(f"❌ FAIL: Found potentially hardcoded credentials: {found_suspicious}")
        return False
    else:
        print("✅ PASS: No other hardcoded credentials found")
        return True

def main():
    """Run all tests and report results"""
    print("=" * 60)
    print("CREDENTIAL REMOVAL VERIFICATION TESTS")
    print("=" * 60)
    
    tests = [
        test_hardcoded_pins_removed,
        test_placeholder_format,
        test_security_notice,
        test_secure_credential_guidelines,
        test_no_other_hardcoded_credentials
    ]
    
    results = []
    for test in tests:
        result = test()
        results.append(result)
        print()
    
    passed = sum(results)
    total = len(results)
    
    print("=" * 60)
    print(f"SUMMARY: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL ACCEPTANCE CRITERIA MET!")
        return True
    else:
        print("❌ Some acceptance criteria not met")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)