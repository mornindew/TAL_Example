#!/usr/bin/env python3
"""
Acceptance criteria verification test for hardcoded credentials removal task.
"""

import re
import sys

def read_readme():
    """Read the README.md file"""
    try:
        with open('README.md', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print("ERROR: README.md not found")
        return None

def test_acceptance_criteria():
    """Test all acceptance criteria"""
    content = read_readme()
    if content is None:
        return False, [], ["README.md not found"]
    
    criteria_met = []
    criteria_failed = []
    
    # Criterion 1: All hardcoded PINs removed from README.md demo account table
    demo_section_match = re.search(r'## Demo account data.*?(?=^## |\Z)', content, re.DOTALL | re.MULTILINE)
    if demo_section_match:
        demo_section = demo_section_match.group(0)
        
        # Extract PIN column values from table
        pin_entries = re.findall(r'\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|\s*([^|]+?)\s*\|', demo_section)
        actual_pins = [pin.strip() for pin in pin_entries if pin.strip().lower() not in ['pin', '---']]
        
        # Check if all PINs are placeholders
        hardcoded_pins = [pin for pin in actual_pins if pin != '[GENERATED]' and re.match(r'\d{4}', pin)]
        
        if not hardcoded_pins:
            criteria_met.append("All hardcoded PINs removed from README.md demo account table")
        else:
            criteria_failed.append(f"Found hardcoded PINs in demo table: {hardcoded_pins}")
    else:
        criteria_failed.append("Demo account data section not found")
    
    # Criterion 2: Placeholder values or credential generation instructions documented
    placeholder_indicators = ['[GENERATED]', 'generated during database setup', 'PIN generation utility']
    found_placeholders = [indicator for indicator in placeholder_indicators if indicator in content]
    
    if found_placeholders:
        criteria_met.append("Placeholder values or credential generation instructions documented")
    else:
        criteria_failed.append("No placeholder values or credential generation instructions found")
    
    # Criterion 3: Security requirements documented for production deployment
    security_section_match = re.search(r'## Security requirements.*', content, re.DOTALL)
    if security_section_match:
        security_section = security_section_match.group(0)
        
        # Check for required security topics
        required_security_topics = [
            'PIN Security and HSM Integration',
            'Credential management', 
            'PCI-DSS compliance',
            'Infrastructure Security',
            'Financial Data Integrity'
        ]
        
        documented_security_topics = []
        for topic in required_security_topics:
            if topic in security_section:
                documented_security_topics.append(topic)
        
        if len(documented_security_topics) == len(required_security_topics):
            criteria_met.append("Security requirements documented for production deployment")
        else:
            missing = set(required_security_topics) - set(documented_security_topics)
            criteria_failed.append(f"Missing security requirements: {list(missing)}")
    else:
        criteria_failed.append("Security requirements section not found")
    
    return len(criteria_failed) == 0, criteria_met, criteria_failed

def main():
    """Main test execution"""
    print("Testing acceptance criteria for hardcoded credentials removal...\n")
    
    success, criteria_met, criteria_failed = test_acceptance_criteria()
    
    print("ACCEPTANCE CRITERIA VERIFICATION RESULTS:")
    print("=" * 50)
    
    if criteria_met:
        print("\n✅ CRITERIA MET:")
        for criterion in criteria_met:
            print(f"  - {criterion}")
    
    if criteria_failed:
        print("\n❌ CRITERIA FAILED:")
        for criterion in criteria_failed:
            print(f"  - {criterion}")
    
    print(f"\nOVERALL RESULT: {'✅ PASS' if success else '❌ FAIL'}")
    
    return success, criteria_met, criteria_failed

if __name__ == "__main__":
    success, met, failed = main()
    sys.exit(0 if success else 1)