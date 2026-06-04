#!/usr/bin/env python3
"""
Test to verify the expected state after credential removal.
This test shows what should be true if the acceptance criteria were met.
"""

import os
import re

def show_expected_vs_actual():
    """Show what the files should look like vs what they actually contain."""
    
    print("EXPECTED STATE vs ACTUAL STATE")
    print("=" * 50)
    
    # Check SETUPDB.TAL
    setupdb_path = "src/SETUPDB.TAL"
    if os.path.exists(setupdb_path):
        with open(setupdb_path, 'r') as f:
            content = f.read()
        
        print("\nSETUPDB.TAL Analysis:")
        print("-" * 20)
        
        # Find lines with credentials
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            if any(pin in line for pin in ['1234', '5678', '9999']):
                print(f"Line {i} ACTUAL  : {line.strip()}")
                if line.strip().startswith('!'):
                    # Comment line - should use placeholders
                    expected = re.sub(r'PIN=\d{4}', 'PIN=XXXX', line)
                    expected = re.sub(r'ACC-\d{5}', '[PLACEHOLDER]', expected)
                    expected = re.sub(r'John K\. Martinez', '[PLACEHOLDER]', expected)
                    expected = re.sub(r'Sarah L\. Chen', '[PLACEHOLDER]', expected)
                    expected = re.sub(r'Demo Corp LLC', '[PLACEHOLDER]', expected)
                    expected = re.sub(r'\$\d+\.\d{2}', '$[PLACEHOLDER]', expected)
                    print(f"Line {i} EXPECTED: {expected.strip()}")
                else:
                    # FUP ADD line - should use placeholders
                    expected = re.sub(r'"ACC-\d{4}"', '"[PLACEHOLDER]"', line)
                    expected = re.sub(r'"[A-Za-z .]+"', '"[PLACEHOLDER]"', expected)
                    expected = re.sub(r'"\d{4}\s*"', '"XXXX"', expected)
                    print(f"Line {i} EXPECTED: {expected.strip()}")
                print()
    
    # Check README.md
    readme_path = "README.md"
    if os.path.exists(readme_path):
        with open(readme_path, 'r') as f:
            content = f.read()
        
        print("\nREADME.md Analysis:")
        print("-" * 18)
        
        # Check if demo table uses placeholders
        if '[PLACEHOLDER]' in content and 'XXXX' in content:
            print("✓ README.md properly uses placeholders in demo account table")
        else:
            print("✗ README.md may not be using proper placeholders")

def main():
    show_expected_vs_actual()

if __name__ == "__main__":
    main()