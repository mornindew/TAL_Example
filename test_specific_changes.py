#!/usr/bin/env python3
"""
Specific test to verify the exact changes made to README.md for security compliance.
"""

import re

def test_specific_pin_replacements():
    """Test that specific PIN patterns were replaced correctly."""
    print("Testing specific PIN replacements...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Find the demo account data table
    table_start = content.find('## Demo account data')
    table_end = content.find('##', table_start + 1)
    if table_end == -1:
        table_end = len(content)
    
    table_section = content[table_start:table_end]
    
    # Verify specific account entries have secure placeholders
    expected_entries = [
        ('ACC-1004', 'John K. Martinez', 'CHECKING', '$4,820.00', '[SECURE_PIN_DEMO1]'),
        ('ACC-2081', 'Sarah L. Chen', 'SAVINGS', '$12,350.00', '[SECURE_PIN_DEMO2]'),
        ('ACC-5530', 'Demo Corp LLC', 'BUSINESS', '$98,210.00', '[SECURE_PIN_DEMO3]')
    ]
    
    all_found = True
    for account, holder, acc_type, balance, pin_placeholder in expected_entries:
        # Create a pattern to match the table row
        pattern = f'\\|\\s*`{re.escape(account)}`\\s*\\|\\s*{re.escape(holder)}\\s*\\|\\s*{re.escape(acc_type)}\\s*\\|\\s*{re.escape(balance)}\\s*\\|\\s*{re.escape(pin_placeholder)}\\s*\\|'
        
        if re.search(pattern, table_section):
            print(f"  ✓ Found secure entry for {account}")
        else:
            print(f"  ✗ Missing or incorrect entry for {account}")
            all_found = False
    
    return all_found

def test_security_notice_content():
    """Test that the security notice contains appropriate content."""
    print("Testing security notice content...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Find the security notice section
    security_notice_start = content.find('⚠️ Security Notice')
    if security_notice_start == -1:
        security_notice_start = content.find('Security Notice')
    
    if security_notice_start == -1:
        print("  ✗ Security notice not found")
        return False
    
    # Get the section from security notice to the next major heading
    next_heading = content.find('###', security_notice_start)
    if next_heading == -1:
        next_heading = len(content)
    
    security_section = content[security_notice_start:next_heading]
    
    # Check for key security concepts
    security_concepts = [
        'secure placeholders',
        'testing and development',
        'Runtime PIN generation',
        'environment variables',
        'test databases',
        'non-production data'
    ]
    
    found_concepts = []
    for concept in security_concepts:
        if concept.lower() in security_section.lower():
            found_concepts.append(concept)
    
    print(f"  Found {len(found_concepts)}/{len(security_concepts)} security concepts")
    print(f"  Found: {found_concepts}")
    
    return len(found_concepts) >= 4  # At least 4 out of 6 concepts should be present

def test_tal_code_example():
    """Test that TAL code example demonstrates secure practices."""
    print("Testing TAL code example...")
    
    with open('README.md', 'r') as f:
        content = f.read()
    
    # Find TAL code blocks
    tal_blocks = re.findall(r'```tal(.*?)```', content, re.DOTALL)
    
    if not tal_blocks:
        print("  ✗ No TAL code examples found")
        return False
    
    # Check the test data generation example
    test_data_example = None
    for block in tal_blocks:
        if 'GENERATE_RANDOM_PIN' in block and 'CREATE_TEST_ACCOUNT' in block:
            test_data_example = block
            break
    
    if not test_data_example:
        print("  ✗ Test data generation example not found")
        return False
    
    # Verify the example demonstrates good practices
    good_practices = [
        'GENERATE_RANDOM_PIN',  # Dynamic PIN generation
        'CREATE_TEST_ACCOUNT',  # Test account creation
        'test_pin_',           # Variable naming for test PINs
        'Test User'            # Test user naming
    ]
    
    found_practices = []
    for practice in good_practices:
        if practice in test_data_example:
            found_practices.append(practice)
    
    print(f"  Found {len(found_practices)}/{len(good_practices)} good practices in TAL example")
    print(f"  Found: {found_practices}")
    
    return len(found_practices) >= 3

def main():
    """Run specific change verification tests."""
    print("=" * 60)
    print("SPECIFIC CHANGES VERIFICATION")
    print("Verifying exact security improvements made to README.md")
    print("=" * 60)
    
    tests = [
        test_specific_pin_replacements,
        test_security_notice_content,
        test_tal_code_example
    ]
    
    results = []
    for test in tests:
        print()
        result = test()
        results.append(result)
    
    print()
    print("=" * 60)
    print("SPECIFIC CHANGES SUMMARY")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Specific tests passed: {passed}/{total}")
    
    if all(results):
        print("✓ ALL SPECIFIC CHANGES VERIFIED")
        return True
    else:
        print("✗ SOME SPECIFIC CHANGES NOT VERIFIED")
        return False

if __name__ == '__main__':
    main()