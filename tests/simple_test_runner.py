#!/usr/bin/env python3
"""
Simple test runner for the audit service without pytest dependencies.
"""

import json
import requests
import uuid
import sys
import os
from datetime import datetime, timezone
from unittest.mock import Mock, patch

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

def test_health_endpoint():
    """Test that the health check endpoint returns 200 OK."""
    try:
        response = requests.get("http://localhost:8080/health", timeout=5)
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        print("✓ Health endpoint test passed")
        return True
    except Exception as e:
        print(f"✗ Health endpoint test failed: {e}")
        return False

def test_log_transaction_commit_endpoint():
    """Test logging a transaction commit via REST API."""
    try:
        correlation_id = str(uuid.uuid4())
        payload = {
            "event_type": "transaction_commit",
            "correlation_id": correlation_id,
            "account_id": "12345678",
            "transaction_type": "withdrawal",
            "amount": 100.00,
            "balance_after": 500.00,
            "terminal_id": "ATM001",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        response = requests.post("http://localhost:8080/audit/log", json=payload, timeout=5)
        assert response.status_code == 201
        assert response.json()["correlation_id"] == correlation_id
        assert "log_id" in response.json()
        print("✓ Transaction commit endpoint test passed")
        return True
    except Exception as e:
        print(f"✗ Transaction commit endpoint test failed: {e}")
        return False

def test_log_security_event_endpoint():
    """Test logging a security event via REST API."""
    try:
        correlation_id = str(uuid.uuid4())
        payload = {
            "event_type": "pin_failure",
            "correlation_id": correlation_id,
            "account_id": "12345678",
            "attempt_number": 2,
            "terminal_id": "ATM001",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        response = requests.post("http://localhost:8080/audit/log", json=payload, timeout=5)
        assert response.status_code == 201
        assert response.json()["correlation_id"] == correlation_id
        print("✓ Security event endpoint test passed")
        return True
    except Exception as e:
        print(f"✗ Security event endpoint test failed: {e}")
        return False

def test_query_audit_logs_endpoint():
    """Test querying audit logs via REST API."""
    try:
        params = {
            "account_id": "12345678",
            "start_time": "2024-01-01T00:00:00Z",
            "end_time": "2024-12-31T23:59:59Z"
        }
        
        response = requests.get("http://localhost:8080/audit/logs", params=params, timeout=5)
        assert response.status_code == 200
        assert "logs" in response.json()
        assert isinstance(response.json()["logs"], list)
        print("✓ Query audit logs endpoint test passed")
        return True
    except Exception as e:
        print(f"✗ Query audit logs endpoint test failed: {e}")
        return False

def test_structured_logging():
    """Test structured JSON logging with correlation IDs."""
    try:
        from audit_service import AuditLogger
        
        logger = AuditLogger()
        correlation_id = str(uuid.uuid4())
        
        # Mock the cloud logger's log_struct method to capture what gets logged
        logged_entries = []
        
        def mock_log_struct(log_entry, severity="INFO"):
            logged_entries.append(log_entry)
            
        logger.cloud_logger.log_struct = mock_log_struct
        
        logger.log_transaction_commit(
            correlation_id=correlation_id,
            account_id="12345678",
            transaction_type="withdrawal",
            amount=100.00,
            balance_after=500.00,
            terminal_id="ATM001"
        )
        
        # Verify the log entry structure
        assert len(logged_entries) == 1
        log_entry = logged_entries[0]
        
        assert log_entry["correlation_id"] == correlation_id
        assert log_entry["event_type"] == "transaction_commit"
        assert log_entry["account_id"] == "****5678"  # Masked
        assert log_entry["transaction_type"] == "withdrawal"
        assert log_entry["amount"] == 100.00
        assert log_entry["balance_after"] == 500.00
        assert log_entry["terminal_id"] == "ATM001"
        assert "timestamp" in log_entry
        assert "severity" in log_entry
        assert "service_name" in log_entry
        assert "integrity_hash" in log_entry
        
        print("✓ Structured logging test passed")
        return True
    except Exception as e:
        print(f"✗ Structured logging test failed: {e}")
        return False

def test_correlation_id_propagation():
    """Test that correlation IDs are properly propagated through log entries."""
    try:
        from audit_service import AuditLogger
        
        logger = AuditLogger()
        correlation_id = str(uuid.uuid4())
        
        # Mock the cloud logger's log_struct method to capture what gets logged
        logged_entries = []
        
        def mock_log_struct(log_entry, severity="INFO"):
            logged_entries.append(log_entry)
            
        logger.cloud_logger.log_struct = mock_log_struct
        
        # Log multiple related events with same correlation ID
        logger.log_session_start(correlation_id, "12345678", "ATM001")
        logger.log_pin_failure(correlation_id, "12345678", 1, "ATM001")
        logger.log_session_end(correlation_id, "12345678", "ATM001")
        
        # Verify all calls used the same correlation ID
        assert len(logged_entries) == 3
        for log_entry in logged_entries:
            assert log_entry["correlation_id"] == correlation_id
            
        print("✓ Correlation ID propagation test passed")
        return True
    except Exception as e:
        print(f"✗ Correlation ID propagation test failed: {e}")
        return False

def test_retention_policy_configuration():
    """Test that retention policies are properly configured."""
    try:
        from audit_service import AuditLogger
        
        logger = AuditLogger()
        
        # Verify retention policies are set
        assert logger.transaction_log_retention_days == 2555  # 7 years
        assert logger.security_log_retention_days == 2555     # 7 years
        assert logger.session_log_retention_days == 365       # 1 year
        
        print("✓ Retention policy configuration test passed")
        return True
    except Exception as e:
        print(f"✗ Retention policy configuration test failed: {e}")
        return False

def test_sensitive_data_masking():
    """Test that sensitive data is properly masked in logs."""
    try:
        from audit_service import AuditLogger
        
        logger = AuditLogger()
        correlation_id = str(uuid.uuid4())
        
        # Mock the cloud logger's log_struct method to capture what gets logged
        logged_entries = []
        
        def mock_log_struct(log_entry, severity="INFO"):
            logged_entries.append(log_entry)
            
        logger.cloud_logger.log_struct = mock_log_struct
        
        logger.log_pin_failure(
            correlation_id=correlation_id,
            account_id="12345678",
            attempt_number=1,
            terminal_id="ATM001"
        )
        
        # Verify account ID is masked
        assert len(logged_entries) == 1
        log_entry = logged_entries[0]
        assert log_entry["account_id"] == "****5678"  # Last 4 digits only
        
        print("✓ Sensitive data masking test passed")
        return True
    except Exception as e:
        print(f"✗ Sensitive data masking test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("Running ATM Audit Service Tests...")
    print("=" * 50)
    
    tests = [
        test_health_endpoint,
        test_log_transaction_commit_endpoint,
        test_log_security_event_endpoint,
        test_query_audit_logs_endpoint,
        test_structured_logging,
        test_correlation_id_propagation,
        test_retention_policy_configuration,
        test_sensitive_data_masking,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} failed with exception: {e}")
            failed += 1
    
    print("=" * 50)
    print(f"Tests completed: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())