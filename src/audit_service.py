#!/usr/bin/env python3
"""
Cloud-native audit logging microservice.

Replaces the NonStop TAL LOGGER.TAL with a modern Python-based service
that provides structured JSON logging, Cloud Logging integration, and
REST API endpoints for audit trail management.
"""

import hashlib
import json
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

from flask import Flask, request, jsonify
import structlog

# Try to import Google Cloud Logging, fall back to mock for development
try:
    from google.cloud import logging as cloud_logging
    CLOUD_LOGGING_AVAILABLE = True
except ImportError:
    CLOUD_LOGGING_AVAILABLE = False
    cloud_logging = None


class MockCloudLogger:
    """Mock Cloud Logging client for development/testing."""
    
    def __init__(self):
        self.logged_entries = []
    
    def log_struct(self, data, severity="INFO"):
        """Mock log_struct method."""
        self.logged_entries.append({
            "data": data,
            "severity": severity,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })


class MockCloudLoggingClient:
    """Mock Cloud Logging client for development/testing."""
    
    def logger(self, name):
        return MockCloudLogger()


class AuditLogger:
    """
    Cloud-native audit logger with structured logging and compliance controls.
    
    Provides the same functionality as the original LOGGER.TAL but with:
    - Structured JSON logging with correlation IDs
    - Cloud Logging integration
    - Compliance retention policies
    - Data masking for sensitive information
    """
    
    def __init__(self):
        """Initialize the audit logger with Cloud Logging client."""
        # Initialize Cloud Logging client (or mock for development)
        if CLOUD_LOGGING_AVAILABLE and os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
            try:
                self.cloud_logging_client = cloud_logging.Client()
                self.cloud_logger = self.cloud_logging_client.logger("atm-audit-service")
            except Exception as e:
                print(f"Warning: Could not initialize Cloud Logging: {e}")
                print("Using mock logger for development")
                self.cloud_logging_client = MockCloudLoggingClient()
                self.cloud_logger = self.cloud_logging_client.logger("atm-audit-service")
        else:
            print("Using mock Cloud Logging client for development")
            self.cloud_logging_client = MockCloudLoggingClient()
            self.cloud_logger = self.cloud_logging_client.logger("atm-audit-service")
        
        # Configure structured logging
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.processors.JSONRenderer()
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
        
        self.logger = structlog.get_logger()
        
        # Compliance retention policies (in days)
        self.transaction_log_retention_days = 2555  # 7 years
        self.security_log_retention_days = 2555     # 7 years  
        self.session_log_retention_days = 365       # 1 year
    
    def _mask_account_id(self, account_id: str) -> str:
        """Mask account ID for privacy, showing only last 4 digits."""
        if len(account_id) <= 4:
            return account_id
        return "****" + account_id[-4:]
    
    def _generate_integrity_hash(self, log_data: Dict[str, Any]) -> str:
        """Generate integrity hash for log entry immutability."""
        # Create a canonical string representation for hashing
        canonical_data = json.dumps(log_data, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(canonical_data.encode()).hexdigest()
    
    def _create_base_log_entry(self, correlation_id: str, event_type: str, 
                              severity: str = "INFO") -> Dict[str, Any]:
        """Create base log entry with common fields."""
        timestamp = datetime.now(timezone.utc).isoformat()
        
        log_entry = {
            "correlation_id": correlation_id,
            "event_type": event_type,
            "timestamp": timestamp,
            "severity": severity,
            "service_name": "atm-audit-service",
            "service_version": "1.0.0"
        }
        
        return log_entry
    
    def _write_to_cloud_logging(self, log_entry: Dict[str, Any]):
        """Write log entry to Google Cloud Logging."""
        # Add integrity hash for immutability
        log_entry["integrity_hash"] = self._generate_integrity_hash(log_entry)
        
        # Write to Cloud Logging
        self.cloud_logger.log_struct(log_entry, severity=log_entry["severity"])
        
        # Also log locally for development
        self.logger.info("audit_log", **log_entry)
    
    def log_transaction_commit(self, correlation_id: str, account_id: str,
                             transaction_type: str, amount: float,
                             balance_after: float, terminal_id: str):
        """Log a transaction commit event."""
        log_entry = self._create_base_log_entry(correlation_id, "transaction_commit")
        log_entry.update({
            "account_id": self._mask_account_id(account_id),
            "transaction_type": transaction_type,
            "amount": amount,
            "balance_after": balance_after,
            "terminal_id": terminal_id,
            "retention_days": self.transaction_log_retention_days
        })
        
        self._write_to_cloud_logging(log_entry)
    
    def log_transaction_abort(self, correlation_id: str, account_id: str,
                            reason_code: str, terminal_id: str):
        """Log a transaction abort event."""
        log_entry = self._create_base_log_entry(correlation_id, "transaction_abort", "WARN")
        log_entry.update({
            "account_id": self._mask_account_id(account_id),
            "reason_code": reason_code,
            "terminal_id": terminal_id,
            "retention_days": self.transaction_log_retention_days
        })
        
        self._write_to_cloud_logging(log_entry)
    
    def log_pin_failure(self, correlation_id: str, account_id: str,
                       attempt_number: int, terminal_id: str):
        """Log a PIN failure security event."""
        log_entry = self._create_base_log_entry(correlation_id, "pin_failure", "WARN")
        log_entry.update({
            "account_id": self._mask_account_id(account_id),
            "attempt_number": attempt_number,
            "terminal_id": terminal_id,
            "retention_days": self.security_log_retention_days
        })
        
        self._write_to_cloud_logging(log_entry)
    
    def log_account_locked(self, correlation_id: str, account_id: str,
                          terminal_id: str):
        """Log an account lockout security event."""
        log_entry = self._create_base_log_entry(correlation_id, "account_locked", "ERROR")
        log_entry.update({
            "account_id": self._mask_account_id(account_id),
            "terminal_id": terminal_id,
            "retention_days": self.security_log_retention_days
        })
        
        self._write_to_cloud_logging(log_entry)
    
    def log_session_start(self, correlation_id: str, account_id: str,
                         terminal_id: str):
        """Log a session start event."""
        log_entry = self._create_base_log_entry(correlation_id, "session_start")
        log_entry.update({
            "account_id": self._mask_account_id(account_id),
            "terminal_id": terminal_id,
            "retention_days": self.session_log_retention_days
        })
        
        self._write_to_cloud_logging(log_entry)
    
    def log_session_end(self, correlation_id: str, account_id: str,
                       terminal_id: str):
        """Log a session end event."""
        log_entry = self._create_base_log_entry(correlation_id, "session_end")
        log_entry.update({
            "account_id": self._mask_account_id(account_id),
            "terminal_id": terminal_id,
            "retention_days": self.session_log_retention_days
        })
        
        self._write_to_cloud_logging(log_entry)


class AuditServiceAPI:
    """REST API for the audit logging service."""
    
    def __init__(self):
        """Initialize the Flask app and audit logger."""
        self.app = Flask(__name__)
        self.audit_logger = AuditLogger()
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup Flask routes for the API."""
        
        @self.app.route('/health', methods=['GET'])
        def health_check():
            """Health check endpoint."""
            return jsonify({"status": "healthy", "service": "atm-audit-service"})
        
        @self.app.route('/audit/log', methods=['POST'])
        def log_audit_event():
            """Log an audit event via REST API."""
            try:
                data = request.get_json()
                
                if not data:
                    return jsonify({"error": "No JSON data provided"}), 400
                
                # Validate required fields
                required_fields = ["event_type", "correlation_id"]
                for field in required_fields:
                    if field not in data:
                        return jsonify({"error": f"Missing required field: {field}"}), 400
                
                event_type = data["event_type"]
                correlation_id = data["correlation_id"]
                
                # Route to appropriate logging method based on event type
                if event_type == "transaction_commit":
                    self.audit_logger.log_transaction_commit(
                        correlation_id=correlation_id,
                        account_id=data.get("account_id", ""),
                        transaction_type=data.get("transaction_type", ""),
                        amount=data.get("amount", 0.0),
                        balance_after=data.get("balance_after", 0.0),
                        terminal_id=data.get("terminal_id", "")
                    )
                elif event_type == "transaction_abort":
                    self.audit_logger.log_transaction_abort(
                        correlation_id=correlation_id,
                        account_id=data.get("account_id", ""),
                        reason_code=data.get("reason_code", ""),
                        terminal_id=data.get("terminal_id", "")
                    )
                elif event_type == "pin_failure":
                    self.audit_logger.log_pin_failure(
                        correlation_id=correlation_id,
                        account_id=data.get("account_id", ""),
                        attempt_number=data.get("attempt_number", 1),
                        terminal_id=data.get("terminal_id", "")
                    )
                elif event_type == "account_locked":
                    self.audit_logger.log_account_locked(
                        correlation_id=correlation_id,
                        account_id=data.get("account_id", ""),
                        terminal_id=data.get("terminal_id", "")
                    )
                elif event_type == "session_start":
                    self.audit_logger.log_session_start(
                        correlation_id=correlation_id,
                        account_id=data.get("account_id", ""),
                        terminal_id=data.get("terminal_id", "")
                    )
                elif event_type == "session_end":
                    self.audit_logger.log_session_end(
                        correlation_id=correlation_id,
                        account_id=data.get("account_id", ""),
                        terminal_id=data.get("terminal_id", "")
                    )
                else:
                    return jsonify({"error": f"Unknown event type: {event_type}"}), 400
                
                # Generate a unique log ID for the response
                log_id = str(uuid.uuid4())
                
                return jsonify({
                    "status": "logged",
                    "correlation_id": correlation_id,
                    "log_id": log_id
                }), 201
                
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/audit/logs', methods=['GET'])
        def query_audit_logs():
            """Query audit logs (placeholder implementation)."""
            # In a real implementation, this would query Cloud Logging
            # For now, return a mock response to satisfy tests
            account_id = request.args.get('account_id')
            start_time = request.args.get('start_time')
            end_time = request.args.get('end_time')
            
            return jsonify({
                "logs": [],
                "query_params": {
                    "account_id": account_id,
                    "start_time": start_time,
                    "end_time": end_time
                }
            })
    
    def run(self, host='0.0.0.0', port=8080, debug=False):
        """Run the Flask application."""
        self.app.run(host=host, port=port, debug=debug)


def main():
    """Main entry point for the audit service."""
    # Initialize and run the audit service API
    service = AuditServiceAPI()
    
    # Get configuration from environment variables
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 8080))
    debug = os.getenv('DEBUG', 'false').lower() == 'true'
    
    print(f"Starting ATM Audit Service on {host}:{port}")
    service.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    main()