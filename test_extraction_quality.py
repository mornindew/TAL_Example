#!/usr/bin/env python3
"""
Additional quality tests for business logic extraction document.
"""

import re
from pathlib import Path

def test_document_quality():
    """Test the quality and completeness of the extraction document"""
    doc_path = Path("docs/business-logic-extraction.md")
    
    if not doc_path.exists():
        print("FAIL: Document not found")
        return False
    
    content = doc_path.read_text()
    
    # Test document structure
    sections = [
        "# Business Logic Extraction",
        "## Procedure-to-Function Mappings", 
        "## Core Transaction Flows",
        "## Data Entities and Relationships",
        "## Service Boundaries",
        "## Business Rules and Constraints"
    ]
    
    missing_sections = []
    for section in sections:
        if section not in content:
            missing_sections.append(section)
    
    if missing_sections:
        print(f"FAIL: Missing sections: {missing_sections}")
        return False
    
    # Test mapping table completeness
    mapping_tables = content.count("| TAL Procedure | Business Function | Module | Microservice Mapping |")
    if mapping_tables < 5:  # Should have multiple mapping tables
        print(f"FAIL: Insufficient mapping tables found: {mapping_tables}")
        return False
    
    # Test transaction flow details
    flow_keywords = ["Input Validation", "Transaction Boundary", "Account Locking", "Business Rule", "Error Handling"]
    missing_flow_elements = []
    for keyword in flow_keywords:
        if keyword not in content:
            missing_flow_elements.append(keyword)
    
    if missing_flow_elements:
        print(f"FAIL: Missing flow elements: {missing_flow_elements}")
        return False
    
    # Test data entity completeness
    entity_fields = ["acct_id", "balance", "available_bal", "pin_block", "txn_type", "txn_amount"]
    missing_fields = []
    for field in entity_fields:
        if field not in content:
            missing_fields.append(field)
    
    if missing_fields:
        print(f"FAIL: Missing entity fields: {missing_fields}")
        return False
    
    # Test business rules specificity
    business_values = ["$1,000", "$50,000", "$25,000", "100000", "5000000", "2500000"]
    found_values = []
    for value in business_values:
        if value in content:
            found_values.append(value)
    
    if len(found_values) < 4:  # Should have specific monetary values
        print(f"FAIL: Insufficient specific business values: {found_values}")
        return False
    
    # Test microservice architecture coverage
    architecture_concepts = ["ACID", "Saga Pattern", "Event Sourcing", "Strong Consistency", "Eventual Consistency"]
    found_concepts = []
    for concept in architecture_concepts:
        if concept in content:
            found_concepts.append(concept)
    
    if len(found_concepts) < 3:
        print(f"FAIL: Insufficient architecture concepts: {found_concepts}")
        return False
    
    print("PASS: Document quality verification successful")
    print(f"  - Document length: {len(content)} characters")
    print(f"  - Mapping tables: {mapping_tables}")
    print(f"  - Flow elements: {len(flow_keywords) - len(missing_flow_elements)}/{len(flow_keywords)}")
    print(f"  - Entity fields: {len(entity_fields) - len(missing_fields)}/{len(entity_fields)}")
    print(f"  - Business values: {len(found_values)}/{len(business_values)}")
    print(f"  - Architecture concepts: {len(found_concepts)}/{len(architecture_concepts)}")
    
    return True

if __name__ == "__main__":
    success = test_document_quality()
    exit(0 if success else 1)