#!/usr/bin/env python3
"""
Test script to verify that hardcoded credentials have been removed from documentation.

This script checks for:
1. PIN values replaced with placeholder text
2. Account details anonymized or removed
3. No credential exposure in any files
"""

import os
import re
import sys
from pathlib import Path

def test_pin_values_replaced():
    """Test that all PIN values have been replaced with placeholder text."""
    failures = []
    
    # Check for hardcoded PIN patterns
    pin_patterns = [
        r'\bPIN\s*=\s*\d{4}\b',  # PIN=1234 format
        r'\b\d{4}\s*"\s*0\s*0\s*0\s*0',  # PIN in FUP ADD format
        r'"[0-9]{4}\s*"',  # Quoted 4-digit numbers that could be PINs
    ]
    
    # Search all files for PIN patterns
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith(('.TAL', '.md')):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                    for i, line in enumerate(content.split('\n'), 1):
                        for pattern in pin_patterns:
                            if re.search(pattern, line, re.IGNORECASE):
                                # Check if it's properly replaced with placeholder
                                if not re.search(r'(XXXX|\[PLACEHOLDER\]|placeholder)', line, re.IGNORECASE):
                                    failures.append(f"{filepath}:{i} - Found hardcoded PIN: {line.strip()}")
                except Exception as e:
                    failures.append(f"Error reading {filepath}: {e}")
    
    return failures

def test_account_details_anonymized():
    """Test that account details have been anonymized or removed."""
    failures = []
    
    # Patterns for sensitive account information
    sensitive_patterns = [
        r'\bACC-\d{5}\b',  # Account numbers like ACC-10042
        r'\b[A-Z][a-z]+\s+[A-Z]\.\s+[A-Z][a-z]+\b',  # Names like "John K. Martinez"
        r'\b[A-Z][a-z]+\s+[A-Z]\.\s+[A-Z][a-z]+\s+LLC\b',  # Company names
        r'\$\d+\.\d{2}',  # Dollar amounts
    ]
    
    # Search all files for sensitive patterns
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith(('.TAL', '.md')):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                    for i, line in enumerate(content.split('\n'), 1):
                        for pattern in sensitive_patterns:
                            matches = re.findall(pattern, line)
                            for match in matches:
                                # Check if it's properly replaced with placeholder
                                if not re.search(r'(\[PLACEHOLDER\]|placeholder|XXXX)', line, re.IGNORECASE):
                                    failures.append(f"{filepath}:{i} - Found sensitive data: {match}")
                except Exception as e:
                    failures.append(f"Error reading {filepath}: {e}")
    
    return failures

def test_no_credential_exposure():
    """Test that no credentials are exposed in any form."""
    failures = []
    
    # Common credential patterns
    credential_patterns = [
        r'\bpassword\s*[:=]\s*\S+',
        r'\bpwd\s*[:=]\s*\S+',
        r'\bsecret\s*[:=]\s*\S+',
        r'\bkey\s*[:=]\s*[A-Za-z0-9+/]{8,}',
        r'\btoken\s*[:=]\s*[A-Za-z0-9+/]{8,}',
    ]
    
    # Search all files for credential patterns
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith(('.TAL', '.md', '.txt', '.conf', '.config')):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                    for i, line in enumerate(content.split('\n'), 1):
                        for pattern in credential_patterns:
                            if re.search(pattern, line, re.IGNORECASE):
                                failures.append(f"{filepath}:{i} - Found potential credential: {line.strip()}")
                except Exception as e:
                    failures.append(f"Error reading {filepath}: {e}")
    
    return failures

def test_placeholder_usage():
    """Test that proper placeholders are used in documentation."""
    success_count = 0
    
    # Check README.md for proper placeholder usage
    readme_path = "README.md"
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Count placeholder usage
        placeholder_patterns = [
            r'\[PLACEHOLDER\]',
            r'XXXX',
        ]
        
        for pattern in placeholder_patterns:
            matches = len(re.findall(pattern, content))
            success_count += matches
    
    return success_count

def main():
    """Run all credential removal tests."""
    print("Testing credential removal from documentation...")
    print("=" * 60)
    
    all_failures = []
    
    # Test 1: PIN values replaced
    print("1. Testing PIN values replacement...")
    pin_failures = test_pin_values_replaced()
    if pin_failures:
        print(f"   FAILED: {len(pin_failures)} issues found")
        all_failures.extend(pin_failures)
    else:
        print("   PASSED: No hardcoded PINs found")
    
    # Test 2: Account details anonymized
    print("2. Testing account details anonymization...")
    account_failures = test_account_details_anonymized()
    if account_failures:
        print(f"   FAILED: {len(account_failures)} issues found")
        all_failures.extend(account_failures)
    else:
        print("   PASSED: Account details properly anonymized")
    
    # Test 3: No credential exposure
    print("3. Testing for credential exposure...")
    credential_failures = test_no_credential_exposure()
    if credential_failures:
        print(f"   FAILED: {len(credential_failures)} issues found")
        all_failures.extend(credential_failures)
    else:
        print("   PASSED: No credential exposure detected")
    
    # Test 4: Placeholder usage
    print("4. Testing placeholder usage...")
    placeholder_count = test_placeholder_usage()
    print(f"   INFO: Found {placeholder_count} proper placeholders")
    
    print("=" * 60)
    
    if all_failures:
        print("OVERALL RESULT: FAILED")
        print(f"Total issues found: {len(all_failures)}")
        print("\nDetailed failures:")
        for failure in all_failures:
            print(f"  - {failure}")
        return 1
    else:
        print("OVERALL RESULT: PASSED")
        print("All credential removal tests passed!")
        return 0

if __name__ == "__main__":
    sys.exit(main())