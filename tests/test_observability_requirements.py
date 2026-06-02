#!/usr/bin/env python3
"""
Test suite to verify cloud-native observability requirements implementation.

This test suite validates that all acceptance criteria are met:
1. Observability requirements document created
2. Structured logging format specified to replace EMS events
3. Metrics and health check endpoints defined for Kubernetes
"""

import json
import os
import re
import unittest
from pathlib import Path


class TestObservabilityRequirements(unittest.TestCase):
    """Test observability requirements document and implementation."""
    
    def setUp(self):
        """Set up test environment."""
        self.repo_root = Path(__file__).parent.parent
        self.docs_dir = self.repo_root / "docs"
        self.src_dir = self.repo_root / "src"
        
    def test_observability_document_exists(self):
        """Test that observability requirements document exists."""
        doc_path = self.docs_dir / "observability-requirements.md"
        self.assertTrue(doc_path.exists(), 
                       "Observability requirements document must exist")
        
    def test_document_has_required_sections(self):
        """Test that the document contains all required sections."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        required_sections = [
            "# Observability Requirements",
            "## Structured Logging",
            "## EMS Event Mapping", 
            "## Metrics",
            "## Health Checks",
            "## Distributed Tracing",
            "## Kubernetes Deployment Considerations"
        ]
        
        for section in required_sections:
            self.assertIn(section, content, 
                         f"Document must contain section: {section}")
    
    def test_structured_logging_format_specified(self):
        """Test that structured JSON logging format is properly specified."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for JSON schema definition
        self.assertIn("JSON Schema", content, 
                     "Document must specify JSON schema for logs")
        
        # Check for required JSON fields
        required_fields = [
            '"timestamp"',
            '"level"', 
            '"service"',
            '"trace_id"',
            '"span_id"',
            '"event_type"',
            '"message"',
            '"context"'
        ]
        
        for field in required_fields:
            self.assertIn(field, content,
                         f"JSON schema must include field: {field}")
    
    def test_log_levels_defined(self):
        """Test that log levels are properly defined to replace EMS severity."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for log level definitions
        log_levels = ["INFO", "WARN", "ERROR"]
        for level in log_levels:
            self.assertIn(level, content,
                         f"Document must define log level: {level}")
            
        # Check EMS mapping
        ems_mappings = [
            "EMS_SEV_INFO",
            "EMS_SEV_WARN", 
            "EMS_SEV_ERROR"
        ]
        
        for mapping in ems_mappings:
            self.assertIn(mapping, content,
                         f"Document must map EMS severity: {mapping}")
    
    def test_ems_event_mapping_complete(self):
        """Test that all EMS events are mapped to new structured events."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for EMS event mapping table
        self.assertIn("EMS Event Mapping", content,
                     "Document must contain EMS event mapping section")
        
        # Check for specific EMS events that need mapping
        ems_events = [
            "EMS_ATM_INFO",
            "EMS_ATM_WARN",
            "EMS_ATM_ERROR", 
            "EMS_TXN_COMMIT",
            "EMS_TXN_ABORT",
            "EMS_PIN_FAIL",
            "EMS_ACCT_LOCK",
            "EMS_SESSION_START",
            "EMS_SESSION_END"
        ]
        
        for event in ems_events:
            self.assertIn(event, content,
                         f"Document must map EMS event: {event}")
    
    def test_metrics_endpoints_defined(self):
        """Test that Prometheus metrics endpoints are defined."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for metrics endpoint definition
        self.assertIn("/metrics", content,
                     "Document must define /metrics endpoint")
        self.assertIn("Prometheus", content,
                     "Document must specify Prometheus format")
        self.assertIn("8080", content,
                     "Document must specify metrics port")
    
    def test_business_metrics_defined(self):
        """Test that business metrics are properly defined."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for business metrics
        business_metrics = [
            "atm_transactions_total",
            "atm_transaction_amount_total",
            "atm_transaction_duration_seconds",
            "atm_account_balance_total",
            "atm_sessions_active",
            "atm_pin_failures_total",
            "atm_accounts_locked_total"
        ]
        
        for metric in business_metrics:
            self.assertIn(metric, content,
                         f"Document must define business metric: {metric}")
    
    def test_technical_metrics_defined(self):
        """Test that technical metrics are properly defined."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for technical metrics
        technical_metrics = [
            "atm_database_operations_total",
            "atm_database_connection_pool_size",
            "atm_tmf_transactions_total",
            "atm_memory_usage_bytes",
            "atm_cpu_usage_percent"
        ]
        
        for metric in technical_metrics:
            self.assertIn(metric, content,
                         f"Document must define technical metric: {metric}")
    
    def test_health_check_endpoints_defined(self):
        """Test that health check endpoints are defined for Kubernetes."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for health check endpoints
        self.assertIn("/health/live", content,
                     "Document must define liveness probe endpoint")
        self.assertIn("/health/ready", content,
                     "Document must define readiness probe endpoint")
        
        # Check for Kubernetes integration
        self.assertIn("livenessProbe", content,
                     "Document must show Kubernetes liveness probe config")
        self.assertIn("readinessProbe", content,
                     "Document must show Kubernetes readiness probe config")
    
    def test_health_check_response_format(self):
        """Test that health check response format is specified."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for JSON response format
        health_fields = [
            '"status"',
            '"timestamp"',
            '"version"',
            '"checks"'
        ]
        
        for field in health_fields:
            self.assertIn(field, content,
                         f"Health check response must include field: {field}")
    
    def test_distributed_tracing_specified(self):
        """Test that distributed tracing requirements are specified."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for tracing requirements
        self.assertIn("Distributed Tracing", content,
                     "Document must contain distributed tracing section")
        self.assertIn("OpenTelemetry", content,
                     "Document must specify OpenTelemetry standard")
        self.assertIn("trace_id", content,
                     "Document must specify trace context")
        self.assertIn("span_id", content,
                     "Document must specify span context")
    
    def test_kubernetes_deployment_considerations(self):
        """Test that Kubernetes deployment considerations are addressed."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for Kubernetes-specific sections
        k8s_topics = [
            "Configuration Management",
            "Service Discovery", 
            "Resource Requirements",
            "Monitoring Stack Integration",
            "Security Considerations"
        ]
        
        for topic in k8s_topics:
            self.assertIn(topic, content,
                         f"Document must address Kubernetes topic: {topic}")
    
    def test_migration_strategy_defined(self):
        """Test that migration strategy from EMS is defined."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for migration phases
        migration_phases = [
            "Phase 1: Parallel Logging",
            "Phase 2: Metrics and Health Checks",
            "Phase 3: Distributed Tracing", 
            "Phase 4: EMS Deprecation"
        ]
        
        for phase in migration_phases:
            self.assertIn(phase, content,
                         f"Document must define migration phase: {phase}")
    
    def test_compliance_requirements_addressed(self):
        """Test that compliance and audit requirements are addressed."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for compliance topics
        compliance_topics = [
            "Compliance and Audit Requirements",
            "Financial Regulations",
            "Audit Trail",
            "Data Retention",
            "Performance Requirements"
        ]
        
        for topic in compliance_topics:
            self.assertIn(topic, content,
                         f"Document must address compliance topic: {topic}")
    
    def test_logger_tal_exists(self):
        """Test that the TAL logger implementation exists."""
        logger_path = self.src_dir / "LOGGER.TAL"
        self.assertTrue(logger_path.exists(),
                       "LOGGER.TAL implementation must exist")
    
    def test_logger_has_ems_integration(self):
        """Test that logger has EMS integration for migration."""
        logger_path = self.src_dir / "LOGGER.TAL"
        with open(logger_path, 'r') as f:
            content = f.read()
            
        # Check for EMS integration
        ems_elements = [
            "EVENTSEND",
            "EMS_SEV_INFO",
            "EMS_SEV_WARN", 
            "EMS_SEV_ERROR",
            "WRITE_EMS_EVENT"
        ]
        
        for element in ems_elements:
            self.assertIn(element, content,
                         f"LOGGER.TAL must contain EMS element: {element}")
    
    def test_logger_has_structured_events(self):
        """Test that logger supports structured event types."""
        logger_path = self.src_dir / "LOGGER.TAL"
        with open(logger_path, 'r') as f:
            content = f.read()
            
        # Check for structured event procedures
        event_procs = [
            "LOG_TXN_COMMIT",
            "LOG_TXN_ABORT",
            "LOG_PIN_FAILURE",
            "LOG_ACCOUNT_LOCKED",
            "LOG_SESSION_START",
            "LOG_SESSION_END"
        ]
        
        for proc in event_procs:
            self.assertIn(proc, content,
                         f"LOGGER.TAL must contain procedure: {proc}")


class TestDocumentationQuality(unittest.TestCase):
    """Test the quality and completeness of documentation."""
    
    def setUp(self):
        """Set up test environment."""
        self.repo_root = Path(__file__).parent.parent
        self.docs_dir = self.repo_root / "docs"
    
    def test_document_structure_valid(self):
        """Test that the document has proper markdown structure."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for proper heading hierarchy using re.search with MULTILINE flag
        main_heading_match = re.search(r'^# ', content, re.MULTILINE)
        self.assertIsNotNone(main_heading_match, "Document must have a main heading")
        
        section_heading_match = re.search(r'^## ', content, re.MULTILINE)
        self.assertIsNotNone(section_heading_match, "Document must have section headings")
        
        # Check for code blocks
        self.assertIn("```json", content,
                     "Document must contain JSON code examples")
        self.assertIn("```yaml", content,
                     "Document must contain YAML code examples")
    
    def test_json_examples_valid(self):
        """Test that JSON examples in the document are valid."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Extract JSON code blocks
        json_blocks = re.findall(r'```json\n(.*?)\n```', content, re.DOTALL)
        
        self.assertGreater(len(json_blocks), 0,
                          "Document must contain JSON examples")
        
        for i, json_block in enumerate(json_blocks):
            try:
                json.loads(json_block)
            except json.JSONDecodeError as e:
                self.fail(f"JSON example {i+1} is invalid: {e}")
    
    def test_yaml_examples_valid(self):
        """Test that YAML examples in the document are valid."""
        doc_path = self.docs_dir / "observability-requirements.md"
        with open(doc_path, 'r') as f:
            content = f.read()
            
        # Check for YAML structure (basic validation)
        yaml_blocks = re.findall(r'```yaml\n(.*?)\n```', content, re.DOTALL)
        
        self.assertGreater(len(yaml_blocks), 0,
                          "Document must contain YAML examples")
        
        for yaml_block in yaml_blocks:
            # Basic YAML structure validation using re.search with MULTILINE flag
            yaml_match = re.search(r'^\s*\w+:', yaml_block, re.MULTILINE)
            self.assertIsNotNone(yaml_match, "YAML must have proper key-value structure")


if __name__ == '__main__':
    unittest.main()