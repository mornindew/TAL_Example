#!/usr/bin/env python3
"""
Test suite to verify Security Remediation Plan acceptance criteria
"""

import os
import re
import json
import unittest
from pathlib import Path

class TestSecurityRemediationPlan(unittest.TestCase):
    """Test cases to verify the security remediation plan meets all acceptance criteria"""
    
    def setUp(self):
        """Set up test environment"""
        self.plan_path = "docs/security-remediation-plan.md"
        self.assertTrue(os.path.exists(self.plan_path), "Security remediation plan document must exist")
        
        with open(self.plan_path, 'r') as f:
            self.plan_content = f.read()
    
    def test_document_exists_and_complete(self):
        """Test that the security remediation plan document exists and is comprehensive"""
        self.assertGreater(len(self.plan_content), 5000, "Document should be comprehensive (>5000 characters)")
        self.assertIn("Security Remediation Plan", self.plan_content)
        self.assertIn("ATM Transaction Processing System", self.plan_content)
    
    def test_prioritized_vulnerability_list_exists(self):
        """Test that a prioritized vulnerability list is present"""
        # Check for vulnerability section
        self.assertIn("Critical Vulnerabilities Identified", self.plan_content)
        
        # Check for priority levels
        priority_patterns = [
            r"Priority 1.*Critical",
            r"Priority 2.*High", 
            r"Priority 3.*Medium"
        ]
        
        for pattern in priority_patterns:
            self.assertTrue(re.search(pattern, self.plan_content, re.IGNORECASE), 
                          f"Missing priority level: {pattern}")
    
    def test_vulnerability_list_has_critical_items(self):
        """Test that critical vulnerabilities are identified and prioritized"""
        critical_vulnerabilities = [
            "Plaintext PIN Storage",
            "Missing Data Encryption", 
            "Insufficient Audit Logging",
            "Weak Access Controls"
        ]
        
        for vuln in critical_vulnerabilities:
            self.assertIn(vuln, self.plan_content, f"Missing critical vulnerability: {vuln}")
    
    def test_vulnerability_risk_assessment(self):
        """Test that vulnerabilities include proper risk assessment"""
        risk_indicators = [
            "Risk Level",
            "Regulatory Impact", 
            "Business Impact",
            "PCI-DSS",
            "ISO 9564"
        ]
        
        for indicator in risk_indicators:
            self.assertIn(indicator, self.plan_content, f"Missing risk indicator: {indicator}")
    
    def test_hsm_integration_strategy_documented(self):
        """Test that HSM integration strategy is properly documented"""
        # Check for HSM integration section
        self.assertIn("HSM Integration Strategy", self.plan_content)
        
        # Check for key HSM components
        hsm_components = [
            "Hardware Security Module",
            "PIN Verification Replacement",
            "Thales payShield",
            "FIPS 140-2",
            "Key Management Architecture"
        ]
        
        for component in hsm_components:
            self.assertIn(component, self.plan_content, f"Missing HSM component: {component}")
    
    def test_pin_verification_replacement_detailed(self):
        """Test that PIN verification replacement is detailed with code examples"""
        # Check for current insecure implementation
        self.assertIn("Current Implementation (INSECURE)", self.plan_content)
        self.assertIn("VERIFY_PIN", self.plan_content)
        
        # Check for secure HSM implementation
        self.assertIn("Secure HSM Implementation", self.plan_content)
        self.assertIn("TANDEM_HSM_VERIFY_PIN", self.plan_content)
        
        # Check for technical details
        technical_details = [
            "ISO-0 PIN block",
            "PIN verification value",
            "encrypted_pin_block",
            "hsm_status"
        ]
        
        for detail in technical_details:
            self.assertIn(detail, self.plan_content, f"Missing technical detail: {detail}")
    
    def test_hsm_architecture_components(self):
        """Test that HSM architecture includes all necessary components"""
        architecture_components = [
            "Master Keys",
            "Working Keys", 
            "Key Rotation",
            "Key Backup",
            "PIN Block Format Migration"
        ]
        
        for component in architecture_components:
            self.assertIn(component, self.plan_content, f"Missing architecture component: {component}")
    
    def test_data_encryption_requirements_specified(self):
        """Test that data encryption requirements are comprehensively specified"""
        # Check for main encryption section
        self.assertIn("Data Encryption Requirements", self.plan_content)
        
        # Check for encryption categories
        encryption_categories = [
            "Data at Rest Encryption",
            "Data in Transit Encryption", 
            "Database Encryption",
            "File System Encryption",
            "Sensitive Field Encryption"
        ]
        
        for category in encryption_categories:
            self.assertIn(category, self.plan_content, f"Missing encryption category: {category}")
    
    def test_encryption_algorithms_specified(self):
        """Test that specific encryption algorithms are specified"""
        algorithms = [
            "AES-256",
            "TLS 1.3",
            "AES-256-GCM",
            "AES-256-CBC",
            "HMAC-SHA256"
        ]
        
        for algorithm in algorithms:
            self.assertIn(algorithm, self.plan_content, f"Missing encryption algorithm: {algorithm}")
    
    def test_cloud_migration_encryption_strategy(self):
        """Test that cloud migration encryption strategy is documented"""
        # Check for cloud migration section
        self.assertIn("Cloud Migration Encryption Strategy", self.plan_content)
        
        # Check for data classification
        self.assertIn("Data Classification", self.plan_content)
        
        classification_levels = [
            "Highly Sensitive",
            "Sensitive", 
            "Internal",
            "Public"
        ]
        
        for level in classification_levels:
            self.assertIn(level, self.plan_content, f"Missing classification level: {level}")
    
    def test_cloud_encryption_requirements_by_classification(self):
        """Test that encryption requirements are specified for each data classification"""
        # Check for encryption requirements by classification
        self.assertIn("Encryption Requirements by Classification", self.plan_content)
        
        # Check for cloud provider requirements
        cloud_requirements = [
            "SOC 2 Type II",
            "PCI-DSS Level 1",
            "Customer-managed keys",
            "Data Residency",
            "Backup Encryption"
        ]
        
        for requirement in cloud_requirements:
            self.assertIn(requirement, self.plan_content, f"Missing cloud requirement: {requirement}")
    
    def test_compliance_requirements_documented(self):
        """Test that compliance requirements are properly documented"""
        # Check for compliance section
        self.assertIn("Compliance Requirements", self.plan_content)
        
        # Check for specific compliance frameworks
        compliance_frameworks = [
            "PCI-DSS 3.2.1",
            "ISO 9564-1:2017",
            "SOX",
            "GDPR"
        ]
        
        for framework in compliance_frameworks:
            self.assertIn(framework, self.plan_content, f"Missing compliance framework: {framework}")
    
    def test_implementation_timeline_present(self):
        """Test that implementation timeline is present and detailed"""
        # Check for timeline section
        self.assertIn("Implementation Timeline", self.plan_content)
        
        # Check for phases
        phases = [
            "Phase 1",
            "Phase 2", 
            "Phase 3"
        ]
        
        for phase in phases:
            self.assertIn(phase, self.plan_content, f"Missing implementation phase: {phase}")
        
        # Check for timeline details
        timeline_elements = [
            "Week",
            "Milestone",
            "Deliverable"
        ]
        
        for element in timeline_elements:
            self.assertIn(element, self.plan_content, f"Missing timeline element: {element}")
    
    def test_risk_assessment_comprehensive(self):
        """Test that risk assessment is comprehensive"""
        # Check for risk assessment section
        self.assertIn("Risk Assessment", self.plan_content)
        
        # Check for risk categories
        risk_categories = [
            "Implementation Risks",
            "High Risk",
            "Medium Risk", 
            "Low Risk",
            "Residual Risks"
        ]
        
        for category in risk_categories:
            self.assertIn(category, self.plan_content, f"Missing risk category: {category}")
    
    def test_success_metrics_defined(self):
        """Test that success metrics are defined"""
        # Check for success metrics section
        self.assertIn("Success Metrics", self.plan_content)
        
        # Check for metric categories
        metric_categories = [
            "Security Metrics",
            "Compliance Metrics",
            "Business Metrics"
        ]
        
        for category in metric_categories:
            self.assertIn(category, self.plan_content, f"Missing metric category: {category}")
    
    def test_document_structure_and_formatting(self):
        """Test that document has proper structure and formatting"""
        # Check for key sections
        required_sections = [
            "Executive Summary",
            "Critical Vulnerabilities Identified",
            "Prioritized Remediation Plan", 
            "HSM Integration Strategy",
            "Data Encryption Requirements",
            "Compliance Requirements",
            "Implementation Timeline",
            "Risk Assessment",
            "Success Metrics"
        ]
        
        for section in required_sections:
            self.assertIn(section, self.plan_content, f"Missing required section: {section}")
    
    def test_technical_implementation_details(self):
        """Test that technical implementation details are provided"""
        # Check for code examples
        self.assertIn("```tal", self.plan_content, "Missing TAL code examples")
        
        # Check for technical specifications
        technical_specs = [
            "STRUCT account_rec",
            "NonStop SQL/MX",
            "Guardian file encryption",
            "DUKPT key management"
        ]
        
        for spec in technical_specs:
            self.assertIn(spec, self.plan_content, f"Missing technical specification: {spec}")

if __name__ == "__main__":
    # Run tests
    unittest.main(verbosity=2, exit=False)