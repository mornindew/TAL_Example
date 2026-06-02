#!/usr/bin/env python3
"""
Test file for TAL source analysis document.
Tests that the analysis document contains required implementation patterns.
"""

import os
import re

def test_analysis_document_exists():
    """Test that the TAL source analysis document exists."""
    assert os.path.exists("docs/tal-source-analysis.md"), "TAL source analysis document should exist"

def test_analysis_contains_implementation_patterns():
    """Test that analysis document identifies key implementation patterns."""
    with open("docs/tal-source-analysis.md", "r") as f:
        content = f.read()
    
    # Check for key implementation patterns
    patterns = [
        "TMF Transaction Pattern",
        "ACID",
        "BEGIN_TMF_TRANSACTION",
        "COMMIT_TMF_TRANSACTION", 
        "ABORT_TMF_TRANSACTION",
        "Enscribe Database Access",
        "READ_ACCOUNT_FOR_UPDATE",
        "WRITEUPDATE",
        "Session State Management",
        "PIN Verification",
        "Business Rules"
    ]
    
    for pattern in patterns:
        assert pattern in content, f"Analysis should contain '{pattern}' implementation pattern"

def test_analysis_contains_data_structures():
    """Test that analysis document extracts key data structures."""
    with open("docs/tal-source-analysis.md", "r") as f:
        content = f.read()
    
    # Check for key data structures
    structures = [
        "account_rec",
        "audit_rec", 
        "session_rec",
        "atm_request_msg",
        "atm_reply_msg",
        "card_data_msg",
        "pin_entry_msg"
    ]
    
    for structure in structures:
        assert structure in content, f"Analysis should contain '{structure}' data structure"

def test_analysis_contains_business_rules():
    """Test that analysis document identifies critical business rules."""
    with open("docs/tal-source-analysis.md", "r") as f:
        content = f.read()
    
    # Check for business rules
    rules = [
        "LIMIT_WITHDRAWAL_MAX",
        "LIMIT_DEPOSIT_MAX", 
        "LIMIT_TRANSFER_MAX",
        "MAX_PIN_ATTEMPTS",
        "PIN verification",
        "Account locking",
        "Insufficient funds",
        "Transaction limits"
    ]
    
    for rule in rules:
        assert rule in content, f"Analysis should contain '{rule}' business rule"

def test_analysis_contains_critical_business_logic():
    """Test that analysis document identifies critical business logic to preserve."""
    with open("docs/tal-source-analysis.md", "r") as f:
        content = f.read()
    
    # Check for critical business logic
    logic = [
        "Atomic transfers",
        "Record locking",
        "Audit trail",
        "Security controls",
        "Error handling",
        "State machine",
        "Transaction rollback"
    ]
    
    for item in logic:
        assert item in content, f"Analysis should identify '{item}' as critical business logic"

def test_analysis_has_proper_structure():
    """Test that analysis document has proper markdown structure."""
    with open("docs/tal-source-analysis.md", "r") as f:
        content = f.read()
    
    # Check for required sections
    sections = [
        "# TAL Source Code Analysis",
        "## Implementation Patterns",
        "## Data Structures", 
        "## Business Rules",
        "## Critical Business Logic",
        "## Modernization Considerations"
    ]
    
    for section in sections:
        assert section in content, f"Analysis should contain '{section}' section"

if __name__ == "__main__":
    test_analysis_document_exists()
    test_analysis_contains_implementation_patterns()
    test_analysis_contains_data_structures()
    test_analysis_contains_business_rules()
    test_analysis_contains_critical_business_logic()
    test_analysis_has_proper_structure()
    print("All tests passed!")