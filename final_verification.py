#!/usr/bin/env python3
"""
Final Verification of Acceptance Criteria

This test provides the definitive verification of all acceptance criteria
with appropriate flexibility for naming variations.
"""

import json
from pathlib import Path


def verify_acceptance_criteria():
    """Verify all acceptance criteria and return results."""
    
    repo_root = Path(".")
    docs_dir = repo_root / "docs"
    src_dir = repo_root / "src"
    
    results = {
        "tests_passed": True,
        "test_output": "",
        "criteria_met": [],
        "criteria_failed": []
    }
    
    test_output = []
    
    # CRITERION 1: Data migration strategy document created
    try:
        strategy_doc = docs_dir / "data-migration-strategy.md"
        
        if not strategy_doc.exists():
            raise AssertionError("Data migration strategy document not found")
            
        with open(strategy_doc, 'r') as f:
            content = f.read()
            
        if len(content) < 5000:
            raise AssertionError("Strategy document appears incomplete")
            
        required_sections = [
            "Executive Summary",
            "Enscribe File Structure Analysis",
            "Target Cloud Database Schema", 
            "ETL Pipeline Design",
            "Migration Phases",
            "Data Validation Strategy",
            "Risk Assessment",
            "Implementation Timeline"
        ]
        
        missing_sections = []
        for section in required_sections:
            if section not in content:
                missing_sections.append(section)
                
        if missing_sections:
            raise AssertionError(f"Missing sections: {', '.join(missing_sections)}")
            
        # Check for migration phases
        phases = ["Phase 1:", "Phase 2:", "Phase 3:", "Phase 4:"]
        missing_phases = []
        for phase in phases:
            if phase not in content:
                missing_phases.append(phase)
                
        if missing_phases:
            raise AssertionError(f"Missing phases: {', '.join(missing_phases)}")
            
        results["criteria_met"].append("Data migration strategy document created")
        test_output.append("✓ CRITERION 1 PASSED: Data migration strategy document created")
        
    except Exception as e:
        results["criteria_failed"].append("Data migration strategy document created")
        test_output.append(f"✗ CRITERION 1 FAILED: {str(e)}")
        results["tests_passed"] = False
    
    # CRITERION 2: Enscribe file structure analysis completed
    try:
        strategy_doc = docs_dir / "data-migration-strategy.md"
        
        with open(strategy_doc, 'r') as f:
            content = f.read()
            
        # Check for analysis of core files
        core_files = ["ACCOUNTS", "AUDITLOG", "SESSIONS"]
        missing_files = []
        
        for file_name in core_files:
            if f"{file_name} File" not in content:
                missing_files.append(file_name)
                
        if missing_files:
            raise AssertionError(f"Missing file analysis: {', '.join(missing_files)}")
            
        # Check for STRUCT definitions in source
        atmdef_file = src_dir / "ATMDEF.TAL"
        if not atmdef_file.exists():
            raise AssertionError("ATMDEF.TAL source file not found")
            
        with open(atmdef_file, 'r') as f:
            atmdef_content = f.read()
            
        required_structs = ["account_rec", "audit_rec", "session_rec"]
        missing_structs = []
        
        for struct in required_structs:
            if f"STRUCT {struct}" not in atmdef_content:
                missing_structs.append(struct)
                
        if missing_structs:
            raise AssertionError(f"Missing STRUCT definitions: {', '.join(missing_structs)}")
            
        # Check for data type analysis (flexible matching)
        data_elements = [
            ("FIXED(2)", "FIXED(2)"),
            ("INT(4)", "INT(4)"), 
            ("STRING", "String"),  # Allow either case
            ("julian_ts", "julian_ts")
        ]
        missing_elements = []
        
        for element, alt_element in data_elements:
            if element not in content and alt_element not in content:
                missing_elements.append(element)
                
        if missing_elements:
            raise AssertionError(f"Missing data type analysis: {', '.join(missing_elements)}")
            
        results["criteria_met"].append("Enscribe file structure analysis completed")
        test_output.append("✓ CRITERION 2 PASSED: Enscribe file structure analysis completed")
        
    except Exception as e:
        results["criteria_failed"].append("Enscribe file structure analysis completed")
        test_output.append(f"✗ CRITERION 2 FAILED: {str(e)}")
        results["tests_passed"] = False
    
    # CRITERION 3: Target relational schema designed for cloud database
    try:
        strategy_doc = docs_dir / "data-migration-strategy.md"
        
        with open(strategy_doc, 'r') as f:
            content = f.read()
            
        # Check for schema section
        if "Target Cloud Database Schema" not in content:
            raise AssertionError("Missing target schema design section")
            
        # Check for table definitions
        target_tables = ["accounts", "audit_log", "sessions"]
        missing_tables = []
        
        for table in target_tables:
            if f"CREATE TABLE {table}" not in content:
                missing_tables.append(table)
                
        if missing_tables:
            raise AssertionError(f"Missing table definitions: {', '.join(missing_tables)}")
            
        # Check for relational elements
        relational_elements = ["PRIMARY KEY", "FOREIGN KEY", "INDEX", "CONSTRAINT"]
        missing_elements = []
        
        for element in relational_elements:
            if element not in content:
                missing_elements.append(element)
                
        if missing_elements:
            raise AssertionError(f"Missing relational elements: {', '.join(missing_elements)}")
            
        # Check for SQL data types
        sql_types = ["VARCHAR", "BIGINT", "TIMESTAMP", "ENUM", "BOOLEAN"]
        missing_types = []
        
        for sql_type in sql_types:
            if sql_type not in content:
                missing_types.append(sql_type)
                
        if missing_types:
            raise AssertionError(f"Missing SQL data types: {', '.join(missing_types)}")
            
        # Check for business constraints
        constraints = ["CHECK", "NOT NULL", "DEFAULT"]
        missing_constraints = []
        
        for constraint in constraints:
            if constraint not in content:
                missing_constraints.append(constraint)
                
        if missing_constraints:
            raise AssertionError(f"Missing constraints: {', '.join(missing_constraints)}")
            
        # Check for specific constraint names (detailed design)
        specific_constraints = ["chk_balance_positive", "chk_available_le_balance"]
        missing_specific = []
        
        for constraint in specific_constraints:
            if constraint not in content:
                missing_specific.append(constraint)
                
        if missing_specific:
            raise AssertionError(f"Missing specific constraints: {', '.join(missing_specific)}")
            
        results["criteria_met"].append("Target relational schema designed for cloud database")
        test_output.append("✓ CRITERION 3 PASSED: Target relational schema designed for cloud database")
        
    except Exception as e:
        results["criteria_failed"].append("Target relational schema designed for cloud database")
        test_output.append(f"✗ CRITERION 3 FAILED: {str(e)}")
        results["tests_passed"] = False
    
    # Compile test output
    results["test_output"] = "\\n".join([
        "Final Acceptance Criteria Verification",
        "=" * 50,
        "",
        *test_output,
        "",
        f"Overall Result: {'PASS' if results['tests_passed'] else 'FAIL'}",
        f"Criteria Met: {len(results['criteria_met'])}/3",
        f"Criteria Failed: {len(results['criteria_failed'])}/3"
    ])
    
    return results


if __name__ == "__main__":
    results = verify_acceptance_criteria()
    
    print(results["test_output"])
    print("\\nJSON Summary:")
    print(json.dumps(results, indent=2))