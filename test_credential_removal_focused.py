#!/usr/bin/env python3
"""
Focused test script to verify that hardcoded credentials have been removed from documentation.

This script specifically checks the acceptance criteria:
1. All PIN values replaced with placeholder text
2. Account details anonymized or removed  
3. Security review confirms no credential exposure
"""

import os
import re
import sys

def test_setupdb_credentials_removed():
    """Test that SETUPDB.TAL has credentials properly replaced with placeholders."""
    failures = []
    setupdb_path = "src/SETUPDB.TAL"
    
    if not os.path.exists(setupdb_path):
        return ["SETUPDB.TAL file not found"]
    
    with open(setupdb_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    
    # Check for hardcoded PINs in actual FUP ADD commands (not comments)
    for i, line in enumerate(lines, 1):
        # Skip comment lines for PIN checks
        if line.strip().startswith('!'):
            continue
            
        # Look for PIN patterns in FUP ADD commands
        if 'FUP ADD' in line and '"' in line:
            # Check for 4-digit PIN patterns
            pin_match = re.search(r'"(\d{4})\s*"', line)
            if pin_match:
                failures.append(f"Line {i}: Found hardcoded PIN '{pin_match.group(1)}' in FUP ADD command")
    
    # Check for real account numbers in FUP ADD commands
    for i, line in enumerate(lines, 1):
        if line.strip().startswith('!'):
            continue
            
        if 'FUP ADD' in line:
            # Look for account patterns like "ACC-1004"
            acc_match = re.search(r'"(ACC-\d{4})"', line)
            if acc_match:
                failures.append(f"Line {i}: Found hardcoded account number '{acc_match.group(1)}' in FUP ADD command")
            
            # Look for real names (not placeholders)
            name_patterns = [
                r'"(John K\. Martinez)',
                r'"(Sarah L\. Chen)', 
                r'"(Demo Corp LLC)'
            ]
            for pattern in name_patterns:
                name_match = re.search(pattern, line)
                if name_match:
                    failures.append(f"Line {i}: Found real name '{name_match.group(1)}' in FUP ADD command")
    
    return failures

def test_readme_placeholders():
    """Test that README.md uses proper placeholders in demo account table."""
    failures = []
    readme_path = "README.md"
    
    if not os.path.exists(readme_path):
        return ["README.md file not found"]
    
    with open(readme_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the demo account data table
    lines = content.split('\n')
    in_demo_table = False
    
    for i, line in enumerate(lines, 1):
        if "Demo account data" in line:
            in_demo_table = True
            continue
        
        if in_demo_table and line.strip().startswith('|') and not line.strip().startswith('|---'):
            # Skip header row
            if 'Account key' in line or 'Holder' in line:
                continue
                
            # Check for placeholders in data rows
            if '|' in line and not '[PLACEHOLDER]' in line and not 'XXXX' in line:
                # This might be a data row without placeholders
                if any(char.isdigit() for char in line) or any(name in line for name in ['John', 'Sarah', 'Demo']):
                    failures.append(f"Line {i}: Demo account table row missing placeholders: {line.strip()}")
        
        # Stop checking after the demo table section
        if in_demo_table and line.strip().startswith('##'):
            break
    
    return failures

def test_no_hardcoded_pins_anywhere():
    """Test that no hardcoded PINs exist anywhere in the codebase."""
    failures = []
    
    # Specific PIN values that should not appear
    forbidden_pins = ['1234', '5678', '9999']
    
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith(('.TAL', '.md')):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    for i, line in enumerate(content.split('\n'), 1):
                        # Skip example lines in comments that are clearly documentation
                        if 'Example:' in line or 'example' in line.lower():
                            continue
                            
                        for pin in forbidden_pins:
                            # Look for the PIN in contexts that suggest it's actual data
                            if pin in line:
                                # Check if it's in a data context (not just documentation)
                                if any(keyword in line for keyword in ['FUP ADD', 'PIN=', '"' + pin]):
                                    failures.append(f"{filepath}:{i} - Found hardcoded PIN {pin}: {line.strip()}")
                
                except Exception as e:
                    failures.append(f"Error reading {filepath}: {e}")
    
    return failures

def count_proper_placeholders():
    """Count the number of proper placeholders used."""
    placeholder_count = 0
    
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith(('.TAL', '.md')):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # Count different types of placeholders
                    placeholder_count += len(re.findall(r'\[PLACEHOLDER\]', content))
                    placeholder_count += len(re.findall(r'\bXXXX\b', content))
                    
                except Exception:
                    pass
    
    return placeholder_count

def main():
    """Run focused credential removal tests."""
    print("Testing credential removal from documentation (Focused)")
    print("=" * 65)
    
    all_failures = []
    
    # Test 1: SETUPDB.TAL credentials removed
    print("1. Testing SETUPDB.TAL credential removal...")
    setupdb_failures = test_setupdb_credentials_removed()
    if setupdb_failures:
        print(f"   FAILED: {len(setupdb_failures)} issues found")
        all_failures.extend(setupdb_failures)
    else:
        print("   PASSED: SETUPDB.TAL credentials properly removed")
    
    # Test 2: README placeholders
    print("2. Testing README.md placeholder usage...")
    readme_failures = test_readme_placeholders()
    if readme_failures:
        print(f"   FAILED: {len(readme_failures)} issues found")
        all_failures.extend(readme_failures)
    else:
        print("   PASSED: README.md uses proper placeholders")
    
    # Test 3: No hardcoded PINs anywhere
    print("3. Testing for hardcoded PINs...")
    pin_failures = test_no_hardcoded_pins_anywhere()
    if pin_failures:
        print(f"   FAILED: {len(pin_failures)} issues found")
        all_failures.extend(pin_failures)
    else:
        print("   PASSED: No hardcoded PINs found")
    
    # Test 4: Count placeholders
    print("4. Counting proper placeholders...")
    placeholder_count = count_proper_placeholders()
    print(f"   INFO: Found {placeholder_count} proper placeholders")
    
    print("=" * 65)
    
    if all_failures:
        print("OVERALL RESULT: FAILED")
        print(f"Total issues found: {len(all_failures)}")
        print("\nDetailed failures:")
        for failure in all_failures:
            print(f"  - {failure}")
        return 1
    else:
        print("OVERALL RESULT: PASSED")
        print("All credential removal acceptance criteria met!")
        return 0

if __name__ == "__main__":
    sys.exit(main())