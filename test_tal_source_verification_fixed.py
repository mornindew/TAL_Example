#!/usr/bin/env python3
"""
Comprehensive test suite to verify TAL source analysis against actual source files.
Tests that the analysis document accurately reflects the implementation patterns,
data structures, and business rules found in the TAL source code.
"""

import os
import re
import glob

def read_file_content(filepath):
    """Read file content safely."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return ""

def test_tal_source_files_exist():
    """Test that all expected TAL source files exist."""
    expected_files = [
        "src/ATMDEF.TAL",
        "src/ATMSVR.TAL", 
        "src/BINDFILE.TAL",
        "src/BUILD.TAL",
        "src/CARDPIN.TAL",
        "src/DBACCESS.TAL",
        "src/LOGGER.TAL",
        "src/SESSION.TAL",
        "src/SETUPDB.TAL",
        "src/TRANSACT.TAL"
    ]
    
    for file_path in expected_files:
        assert os.path.exists(file_path), f"TAL source file {file_path} should exist"

def test_data_structures_in_atmdef():
    """Test that ATMDEF.TAL contains the data structures described in analysis."""
    content = read_file_content("src/ATMDEF.TAL")
    
    # Test for struct definitions
    structs = [
        "STRUCT account_rec",
        "STRUCT audit_rec", 
        "STRUCT session_rec",
        "STRUCT log_entry"
    ]
    
    for struct in structs:
        assert struct in content, f"ATMDEF.TAL should contain '{struct}' definition"
    
    # Test for specific fields in account_rec
    account_fields = [
        "acct_id[0:7]",
        "holder_name[0:29]",
        "acct_type[0:9]",
        "FIXED(2) balance",
        "FIXED(2) available_bal",
        "pin_block[0:7]",
        "pin_attempts",
        "acct_status",
        "acct_flags"
    ]
    
    for field in account_fields:
        assert field in content, f"account_rec should contain field '{field}'"

def test_business_rules_in_atmdef():
    """Test that ATMDEF.TAL contains business rule literals described in analysis."""
    content = read_file_content("src/ATMDEF.TAL")
    
    # Test for transaction limits
    limits = [
        "LIMIT_WITHDRAWAL_MAX = 100000",
        "LIMIT_DEPOSIT_MAX    = 5000000", 
        "LIMIT_TRANSFER_MAX   = 2500000",
        "MAX_PIN_ATTEMPTS     = 3"
    ]
    
    for limit in limits:
        assert limit in content, f"ATMDEF.TAL should contain business rule '{limit}'"
    
    # Test for status codes
    status_codes = [
        "STATUS_SUCCESS",
        "STATUS_ERR_INVALID_AMT",
        "STATUS_ERR_INSUFF_FUNDS",
        "STATUS_ERR_LIMIT_EXCEED",
        "STATUS_ERR_PIN_FAIL",
        "STATUS_ERR_ACCT_LOCKED"
    ]
    
    for code in status_codes:
        assert code in content, f"ATMDEF.TAL should contain status code '{code}'"

def test_tmf_transaction_pattern_in_transact():
    """Test that TRANSACT.TAL implements TMF transaction pattern described in analysis."""
    content = read_file_content("src/TRANSACT.TAL")
    
    # Test for TMF transaction calls
    tmf_calls = [
        "BEGIN_TMF_TRANSACTION",
        "COMMIT_TMF_TRANSACTION",
        "ABORT_TMF_TRANSACTION"
    ]
    
    for call in tmf_calls:
        assert call in content, f"TRANSACT.TAL should contain TMF call '{call}'"
    
    # Test for transaction procedures
    procedures = [
        "PROC VERIFY_PIN",
        "PROC DEBIT_ACCOUNT", 
        "PROC CREDIT_ACCOUNT",
        "PROC TRANSFER_FUNDS",
        "PROC GET_ACCOUNT_BALANCE"
    ]
    
    for proc in procedures:
        assert proc in content, f"TRANSACT.TAL should contain '{proc}'"

def test_database_access_pattern():
    """Test that database access patterns are implemented as described."""
    # Test for Enscribe access procedures
    db_procedures = [
        "READ_ACCOUNT_RECORD",
        "READ_ACCOUNT_FOR_UPDATE", 
        "UPDATE_ACCOUNT_RECORD",
        "WRITE_AUDIT_RECORD"
    ]
    
    for proc in db_procedures:
        # Check if procedure is defined in DBACCESS or referenced in TRANSACT
        dbaccess_content = read_file_content("src/DBACCESS.TAL")
        transact_content = read_file_content("src/TRANSACT.TAL")
        
        found = proc in dbaccess_content or proc in transact_content
        assert found, f"Database procedure '{proc}' should be implemented"

def test_pin_verification_logic():
    """Test that PIN verification logic matches analysis description."""
    content = read_file_content("src/TRANSACT.TAL")
    
    # Test for PIN verification implementation
    pin_logic = [
        "acct_buf.acct_status = 2",  # Check for locked account
        "STATUS_ERR_ACCT_LOCKED",
        "entered_pin[i] <> acct_buf.pin_block[i]",  # PIN comparison
        "STATUS_ERR_PIN_FAIL"
    ]
    
    for logic in pin_logic:
        assert logic in content, f"PIN verification should contain logic '{logic}'"

def test_atomic_transfer_implementation():
    """Test that transfer funds implements atomic transaction as described."""
    content = read_file_content("src/TRANSACT.TAL")
    
    # Test for atomic transfer characteristics
    transfer_features = [
        "PROC TRANSFER_FUNDS",
        "READ_ACCOUNT_FOR_UPDATE(src_acct_id",
        "READ_ACCOUNT_FOR_UPDATE(dst_acct_id", 
        "src_buf.balance       := src_buf.balance       - amount",
        "dst_buf.balance       := dst_buf.balance       + amount",
        "TXN_TRANSFER_DR",
        "TXN_TRANSFER_CR"
    ]
    
    for feature in transfer_features:
        assert feature in content, f"Transfer funds should implement '{feature}'"

def test_session_state_management():
    """Test that session state management is implemented as described."""
    session_content = read_file_content("src/SESSION.TAL")
    atmdef_content = read_file_content("src/ATMDEF.TAL")
    
    # Test for session states
    states = [
        "STATE_IDLE",
        "STATE_CARD_READ",
        "STATE_PIN_ENTRY", 
        "STATE_AUTHED",
        "STATE_TXN_SELECT"
    ]
    
    for state in states:
        assert state in atmdef_content, f"Session state '{state}' should be defined"

def test_error_handling_patterns():
    """Test that error handling patterns are consistently implemented."""
    transact_content = read_file_content("src/TRANSACT.TAL")
    
    # Test for error handling patterns
    error_patterns = [
        "IF.*<> STATUS_SUCCESS THEN",
        "CALL ABORT_TMF_TRANSACTION",
        "CALL LOG_.*ABORT",
        ".status := .*ERR_"
    ]
    
    for pattern in error_patterns:
        matches = re.search(pattern, transact_content, re.IGNORECASE)
        assert matches, f"Error handling pattern '{pattern}' should be implemented"

def test_audit_trail_implementation():
    """Test that audit trail is implemented as described in analysis."""
    transact_content = read_file_content("src/TRANSACT.TAL")
    atmdef_content = read_file_content("src/ATMDEF.TAL")
    
    # Test for audit record structure
    audit_fields = [
        "julian_ts",
        "seq_num",
        "txn_type", 
        "src_acct_id",
        "dst_acct_id",
        "txn_amount",
        "balance_after",
        "txn_status"
    ]
    
    for field in audit_fields:
        assert field in atmdef_content, f"Audit record should contain field '{field}'"
    
    # Test for audit record creation
    assert "BUILD_AUDIT_REC" in transact_content, "Should build audit records"
    assert "WRITE_AUDIT_RECORD" in transact_content, "Should write audit records"

def test_fixed_point_arithmetic():
    """Test that FIXED(2) arithmetic is used for monetary amounts."""
    atmdef_content = read_file_content("src/ATMDEF.TAL")
    
    # Test for FIXED(2) declarations
    fixed_declarations = [
        "FIXED(2) balance",
        "FIXED(2) available_bal",
        "FIXED(2) txn_amount",
        "FIXED(2) balance_after"
    ]
    
    for declaration in fixed_declarations:
        assert declaration in atmdef_content, f"Should use FIXED(2) for '{declaration}'"

def test_transaction_type_codes():
    """Test that transaction type codes are defined as described."""
    content = read_file_content("src/ATMDEF.TAL")
    
    # Test for transaction type literals
    txn_types = [
        "TXN_WITHDRAWAL    = 1",
        "TXN_DEPOSIT       = 2", 
        "TXN_TRANSFER_DR   = 3",
        "TXN_TRANSFER_CR   = 4",
        "TXN_BALANCE_INQ   = 5"
    ]
    
    for txn_type in txn_types:
        assert txn_type in content, f"Transaction type '{txn_type}' should be defined"

def test_analysis_completeness():
    """Test that analysis document covers all critical aspects."""
    analysis_content = read_file_content("docs/tal-source-analysis.md")
    
    # Test that analysis describes actual data structure sizes
    size_descriptions = [
        "80 bytes",  # account_rec
        "64 bytes",  # audit_rec
        "48 bytes"   # session_rec
    ]
    
    for size in size_descriptions:
        assert size in analysis_content, f"Analysis should mention record size '{size}'"
    
    # Test that analysis covers modernization considerations
    modernization_topics = [
        "Must Preserve",
        "ACID Transaction Semantics",
        "Record Locking Behavior",
        "Business Rule Enforcement",
        "Audit Trail Completeness"
    ]
    
    for topic in modernization_topics:
        assert topic in analysis_content, f"Analysis should cover modernization topic '{topic}'"

def test_critical_business_logic_preservation():
    """Test that analysis identifies all critical business logic that must be preserved."""
    analysis_content = read_file_content("docs/tal-source-analysis.md")
    
    # Critical business logic items
    critical_logic = [
        "Atomic transfers",
        "Record locking",
        "Audit trail",
        "PIN verification",
        "Transaction limits",
        "Error handling",
        "State machine"
    ]
    
    for logic in critical_logic:
        assert logic in analysis_content, f"Analysis should identify '{logic}' as critical"

if __name__ == "__main__":
    print("Running comprehensive TAL source verification tests...")
    
    test_tal_source_files_exist()
    print("✓ TAL source files exist")
    
    test_data_structures_in_atmdef()
    print("✓ Data structures verified in ATMDEF.TAL")
    
    test_business_rules_in_atmdef()
    print("✓ Business rules verified in ATMDEF.TAL")
    
    test_tmf_transaction_pattern_in_transact()
    print("✓ TMF transaction pattern verified in TRANSACT.TAL")
    
    test_database_access_pattern()
    print("✓ Database access patterns verified")
    
    test_pin_verification_logic()
    print("✓ PIN verification logic verified")
    
    test_atomic_transfer_implementation()
    print("✓ Atomic transfer implementation verified")
    
    test_session_state_management()
    print("✓ Session state management verified")
    
    test_error_handling_patterns()
    print("✓ Error handling patterns verified")
    
    test_audit_trail_implementation()
    print("✓ Audit trail implementation verified")
    
    test_fixed_point_arithmetic()
    print("✓ FIXED(2) arithmetic verified")
    
    test_transaction_type_codes()
    print("✓ Transaction type codes verified")
    
    test_analysis_completeness()
    print("✓ Analysis document completeness verified")
    
    test_critical_business_logic_preservation()
    print("✓ Critical business logic preservation verified")
    
    print("\nAll comprehensive verification tests passed!")