#!/usr/bin/env python3
"""
Additional test to verify document quality and completeness
"""

import os
import re

def test_document_quality():
    """Test the quality and completeness of the regulatory compliance document"""
    
    doc_path = "docs/regulatory-compliance-requirements.md"
    
    if not os.path.exists(doc_path):
        print("✗ Document not found")
        return False
    
    with open(doc_path, 'r') as f:
        content = f.read()
    
    # Test document structure
    print("Testing document structure...")
    
    # Check for main sections
    main_sections = [
        "Executive Summary",
        "PCI-DSS Requirements", 
        "ISO 9564 PIN Security Requirements",
        "Banking Regulation Requirements",
        "Data Residency and Sovereignty",
        "Encryption Requirements",
        "Audit Trail Requirements", 
        "Access Control Requirements",
        "Compliance Validation Checklist",
        "Architecture Component Mapping"
    ]
    
    for section in main_sections:
        if f"## {section}" in content:
            print(f"✓ {section} section found")
        else:
            print(f"✗ {section} section missing")
            return False
    
    # Test content quality
    print("\nTesting content quality...")
    
    # Check for architecture mappings
    architecture_mappings = content.count("**Architecture Mapping**:")
    print(f"✓ Found {architecture_mappings} architecture mappings")
    
    # Check for cloud implementations
    cloud_implementations = content.count("**Cloud Implementation**:")
    print(f"✓ Found {cloud_implementations} cloud implementation sections")
    
    # Check for controls
    controls = content.count("**Controls**:")
    print(f"✓ Found {controls} control sections")
    
    # Check for checklist items
    checklist_items = len(re.findall(r'- \[ \]', content))
    print(f"✓ Found {checklist_items} checklist items")
    
    # Check document length (should be comprehensive)
    lines = len(content.split('\n'))
    print(f"✓ Document has {lines} lines")
    
    # Validate minimum requirements
    if (architecture_mappings >= 30 and 
        cloud_implementations >= 30 and 
        controls >= 30 and 
        checklist_items >= 80 and 
        lines >= 600):
        print("\n✓ Document quality validation PASSED")
        return True
    else:
        print("\n✗ Document quality validation FAILED")
        return False

if __name__ == "__main__":
    test_document_quality()