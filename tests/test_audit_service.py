#!/usr/bin/env python3
"""
Test suite for the cloud-native audit logging microservice.
Tests the REST API endpoints, structured JSON logging, and Cloud Logging integration.
"""

import json
import pytest
import requests
import uuid
from unittest.mock import Mock, patch
from datetime import datetime, timezone


class TestAuditServiceAPI:
    """Test the REST API endpoints of the audit logging service."""
    
    BASE_URL = "http://localhost:8080"
    
    def test_health_endpoint_returns_ok(self):
        """Test that the health check endpoint returns 200 OK."""
        response = requests.get(f"{self.BASE_URL}/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_log_transaction_commit_endpoint(self):
        """Test logging a transaction commit via REST API."""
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
        
        response = requests.post(f"{self.BASE_URL}/audit/log", json=payload)
        assert response.status_code == 201
        assert response.json()["correlation_id"] == correlation_id
        assert "log_id" in response.json()
    
    def test_log_security_event_endpoint(self):
        """Test logging a security event via REST API."""
        correlation_id = str(uuid.uuid4())
        payload = {
            "event_type": "pin_failure",
            "correlation_id": correlation_id,
            "account_id": "12345678",
            "attempt_number": 2,
            "terminal_id": "ATM001",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        response = requests.post(f"{self.BASE_URL}/audit/log", json=payload)
        assert response.status_code == 201
        assert response.json()["correlation_id"] == correlation_id
    
    def test_query_audit_logs_endpoint(self):
        """Test querying audit logs via REST API."""
        params = {
            "account_id": "12345678",
            "start_time": "2024-01-01T00:00:00Z",
            "end_time": "2024-12-31T23:59:59Z"
        }
        
        response = requests.get(f"{self.BASE_URL}/audit/logs", params=params)
        assert response.status_code == 200
        assert "logs" in response.json()
        assert isinstance(response.json()["logs"], list)


class TestStructuredLogging:
    """Test structured JSON logging with correlation IDs."""
    
    def test_log_entry_has_required_fields(self):
        """Test that log entries contain all required structured fields."""
        from src.audit_service import AuditLogger
        
        logger = AuditLogger()
        correlation_id = str(uuid.uuid4())
        
        with patch.object(logger, '_write_to_cloud_logging') as mock_write:
            logger.log_transaction_commit(
                correlation_id=correlation_id,
                account_id="12345678",
                transaction_type="withdrawal",
                amount=100.00,
                balance_after=500.00,
                terminal_id="ATM001"
            )
            
            # Verify the log entry structure
            mock_write.assert_called_once()
            log_entry = mock_write.call_args[0][0]
            
            assert log_entry["correlation_id"] == correlation_id
            assert log_entry["event_type"] == "transaction_commit"
            assert log_entry["account_id"] == "12345678"
            assert log_entry["transaction_type"] == "withdrawal"
            assert log_entry["amount"] == 100.00
            assert log_entry["balance_after"] == 500.00
            assert log_entry["terminal_id"] == "ATM001"
            assert "timestamp" in log_entry
            assert "severity" in log_entry
            assert "service_name" in log_entry
    
    def test_correlation_id_propagation(self):
        """Test that correlation IDs are properly propagated through log entries."""
        from src.audit_service import AuditLogger
        
        logger = AuditLogger()
        correlation_id = str(uuid.uuid4())
        
        with patch.object(logger, '_write_to_cloud_logging') as mock_write:
            # Log multiple related events with same correlation ID
            logger.log_session_start(correlation_id, "12345678", "ATM001")
            logger.log_pin_failure(correlation_id, "12345678", 1, "ATM001")
            logger.log_session_end(correlation_id, "12345678", "ATM001")
            
            # Verify all calls used the same correlation ID
            assert mock_write.call_count == 3
            for call in mock_write.call_args_list:
                log_entry = call[0][0]
                assert log_entry["correlation_id"] == correlation_id


class TestCloudLoggingIntegration:
    """Test Cloud Logging integration and retention policies."""
    
    @patch('google.cloud.logging.Client')
    def test_cloud_logging_client_initialization(self, mock_client):
        """Test that Cloud Logging client is properly initialized."""
        from src.audit_service import AuditLogger
        
        logger = AuditLogger()
        mock_client.assert_called_once()
    
    @patch('google.cloud.logging.Client')
    def test_log_entry_written_to_cloud_logging(self, mock_client):
        """Test that log entries are written to Cloud Logging."""
        from src.audit_service import AuditLogger
        
        mock_logger = Mock()
        mock_client.return_value.logger.return_value = mock_logger
        
        logger = AuditLogger()
        correlation_id = str(uuid.uuid4())
        
        logger.log_transaction_commit(
            correlation_id=correlation_id,
            account_id="12345678",
            transaction_type="withdrawal",
            amount=100.00,
            balance_after=500.00,
            terminal_id="ATM001"
        )
        
        # Verify log was written to Cloud Logging
        mock_logger.log_struct.assert_called_once()
        log_data = mock_logger.log_struct.call_args[0][0]
        assert log_data["correlation_id"] == correlation_id
    
    def test_retention_policy_configuration(self):
        """Test that retention policies are properly configured."""
        from src.audit_service import AuditLogger
        
        logger = AuditLogger()
        
        # Verify retention policies are set
        assert logger.transaction_log_retention_days == 2555  # 7 years
        assert logger.security_log_retention_days == 2555     # 7 years
        assert logger.session_log_retention_days == 365       # 1 year


class TestComplianceControls:
    """Test compliance and audit controls."""
    
    def test_immutable_log_entries(self):
        """Test that log entries are immutable once written."""
        from src.audit_service import AuditLogger
        
        logger = AuditLogger()
        correlation_id = str(uuid.uuid4())
        
        with patch.object(logger, '_write_to_cloud_logging') as mock_write:
            logger.log_transaction_commit(
                correlation_id=correlation_id,
                account_id="12345678",
                transaction_type="withdrawal",
                amount=100.00,
                balance_after=500.00,
                terminal_id="ATM001"
            )
            
            # Verify log entry contains integrity hash
            log_entry = mock_write.call_args[0][0]
            assert "integrity_hash" in log_entry
    
    def test_sensitive_data_masking(self):
        """Test that sensitive data is properly masked in logs."""
        from src.audit_service import AuditLogger
        
        logger = AuditLogger()
        correlation_id = str(uuid.uuid4())
        
        with patch.object(logger, '_write_to_cloud_logging') as mock_write:
            logger.log_pin_failure(
                correlation_id=correlation_id,
                account_id="12345678",
                attempt_number=1,
                terminal_id="ATM001"
            )
            
            # Verify account ID is masked
            log_entry = mock_write.call_args[0][0]
            assert log_entry["account_id"] == "****5678"  # Last 4 digits only


if __name__ == "__main__":
    pytest.main([__file__])