#!/usr/bin/env python3
"""
Test suite to verify HSM Integration Architecture meets acceptance criteria.

This test suite validates:
1. HSM integration architecture document exists and is comprehensive
2. Google Cloud HSM or external HSM integration approach is specified
3. PIN verification workflow is designed to meet ISO 9564 requirements
"""

import os
import re
import json
from pathlib import Path

class TestHSMIntegrationArchitecture:
    """Test class for HSM integration architecture verification."""
    
    def __init__(self):
        self.repo_root = Path(__file__).parent.parent
        self.docs_path = self.repo_root / "docs"
        self.src_path = self.repo_root / "src"
        self.test_results = {
            "tests_passed": True,
            "test_output": [],
            "criteria_met": [],
            "criteria_failed": []
        }
    
    def log_test(self, test_name, passed, message):
        """Log test result."""
        status = "PASS" if passed else "FAIL"
        self.test_results["test_output"].append(f"{status}: {test_name} - {message}")
        if not passed:
            self.test_results["tests_passed"] = False
    
    def test_architecture_document_exists(self):
        """Test that HSM integration architecture document exists."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if doc_path.exists():
            self.log_test("Architecture Document Exists", True, 
                         "HSM integration architecture document found")
            self.test_results["criteria_met"].append("HSM integration architecture document created")
            return True
        else:
            self.log_test("Architecture Document Exists", False, 
                         "HSM integration architecture document not found")
            self.test_results["criteria_failed"].append("HSM integration architecture document created")
            return False
    
    def test_document_comprehensiveness(self):
        """Test that the architecture document is comprehensive."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Document Comprehensiveness", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Required sections for comprehensive architecture
        required_sections = [
            "Overview",
            "Current State Analysis", 
            "HSM Integration Approach",
            "PIN Verification Workflow",
            "Security Architecture",
            "Implementation Plan",
            "Risk Assessment"
        ]
        
        missing_sections = []
        for section in required_sections:
            if section not in content:
                missing_sections.append(section)
        
        if not missing_sections:
            self.log_test("Document Comprehensiveness", True, 
                         "All required architecture sections present")
            return True
        else:
            self.log_test("Document Comprehensiveness", False, 
                         f"Missing sections: {', '.join(missing_sections)}")
            return False
    
    def test_google_cloud_hsm_integration(self):
        """Test that Google Cloud HSM integration approach is specified."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Google Cloud HSM Integration", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for Google Cloud HSM specific content
        google_cloud_indicators = [
            "Google Cloud HSM",
            "Google Cloud KMS",
            "Cloud HSM",
            "PKCS#11 interface for NonStop integration",
            "Google Cloud SDK"
        ]
        
        found_indicators = []
        for indicator in google_cloud_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 3:  # At least 3 indicators should be present
            self.log_test("Google Cloud HSM Integration", True, 
                         f"Google Cloud HSM integration specified with: {', '.join(found_indicators)}")
            self.test_results["criteria_met"].append("Google Cloud HSM integration approach specified")
            return True
        else:
            self.log_test("Google Cloud HSM Integration", False, 
                         f"Insufficient Google Cloud HSM details. Found: {', '.join(found_indicators)}")
            return False
    
    def test_external_hsm_integration(self):
        """Test that external HSM integration approach is specified."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("External HSM Integration", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for external HSM specific content
        external_hsm_indicators = [
            "External HSM Integration",
            "Network HSM",
            "Thales Luna",
            "Utimaco",
            "SafeNet",
            "network HSM clusters",
            "dedicated HSM appliance"
        ]
        
        found_indicators = []
        for indicator in external_hsm_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 3:  # At least 3 indicators should be present
            self.log_test("External HSM Integration", True, 
                         f"External HSM integration specified with: {', '.join(found_indicators)}")
            self.test_results["criteria_met"].append("External HSM integration approach specified")
            return True
        else:
            self.log_test("External HSM Integration", False, 
                         f"Insufficient external HSM details. Found: {', '.join(found_indicators)}")
            return False
    
    def test_iso_9564_compliance(self):
        """Test that PIN verification workflow meets ISO 9564 requirements."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("ISO 9564 Compliance", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for ISO 9564 compliance indicators
        iso_9564_indicators = [
            "ISO 9564",
            "PIN never exist in plaintext",
            "secure cryptographic device",
            "PIN verification performed within secure boundary",
            "ISO-0 PIN block",
            "PIN Block Format",
            "Hardware Security Module"
        ]
        
        found_indicators = []
        for indicator in iso_9564_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 5:  # At least 5 indicators should be present
            self.log_test("ISO 9564 Compliance", True, 
                         f"ISO 9564 compliance addressed with: {', '.join(found_indicators)}")
            self.test_results["criteria_met"].append("PIN verification workflow designed to meet ISO 9564 requirements")
            return True
        else:
            self.log_test("ISO 9564 Compliance", False, 
                         f"Insufficient ISO 9564 compliance details. Found: {', '.join(found_indicators)}")
            self.test_results["criteria_failed"].append("PIN verification workflow designed to meet ISO 9564 requirements")
            return False
    
    def test_pin_workflow_design(self):
        """Test that PIN verification workflow is properly designed."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("PIN Workflow Design", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for PIN workflow design elements
        workflow_indicators = [
            "PIN Verification Workflow",
            "Enhanced VERIFY_PIN Procedure",
            "HSM_VERIFY_PIN_BLOCK",
            "encrypted_pin_block",
            "PIN Entry phase",
            "HSM Verification phase",
            "Security Boundary Enforcement"
        ]
        
        found_indicators = []
        for indicator in workflow_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 5:  # At least 5 indicators should be present
            self.log_test("PIN Workflow Design", True, 
                         f"PIN workflow properly designed with: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("PIN Workflow Design", False, 
                         f"Insufficient PIN workflow design. Found: {', '.join(found_indicators)}")
            return False
    
    def test_security_architecture(self):
        """Test that security architecture is properly defined."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Security Architecture", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for security architecture elements
        security_indicators = [
            "Security Architecture",
            "key hierarchy",
            "Master Key",
            "Access Control",
            "Tamper Detection",
            "Secure Communication",
            "HSM Security Boundary"
        ]
        
        found_indicators = []
        for indicator in security_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 5:  # At least 5 indicators should be present
            self.log_test("Security Architecture", True, 
                         f"Security architecture properly defined with: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Security Architecture", False, 
                         f"Insufficient security architecture details. Found: {', '.join(found_indicators)}")
            return False
    
    def test_implementation_plan(self):
        """Test that implementation plan is provided."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Implementation Plan", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for implementation plan elements
        plan_indicators = [
            "Implementation Plan",
            "phase 1",
            "phase 2", 
            "phase 3",
            "phase 4",
            "Infrastructure Setup",
            "Integration Development",
            "testing and Validation",
            "deployment and migration"
        ]
        
        found_indicators = []
        for indicator in plan_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 6:  # At least 6 indicators should be present
            self.log_test("Implementation Plan", True, 
                         f"Implementation plan provided with: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Implementation Plan", False, 
                         f"Insufficient implementation plan details. Found: {', '.join(found_indicators)}")
            return False
    
    def test_current_pin_vulnerability_analysis(self):
        """Test that current PIN vulnerability is properly analyzed."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Current PIN Vulnerability Analysis", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for vulnerability analysis
        vulnerability_indicators = [
            "Security Vulnerability Analysis",
            "plaintext PIN comparison",
            "PINs are stored in plaintext",
            "PIN comparison occurs in application memory",
            "Violates ISO 9564 requirements"
        ]
        
        found_indicators = []
        for indicator in vulnerability_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 3:  # At least 3 indicators should be present
            self.log_test("Current PIN Vulnerability Analysis", True, 
                         f"Current vulnerabilities properly analyzed: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Current PIN Vulnerability Analysis", False, 
                         f"Insufficient vulnerability analysis. Found: {', '.join(found_indicators)}")
            return False
    
    def test_tal_code_integration_points(self):
        """Test that TAL code integration points are identified."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("TAL Code Integration Points", False, 
                         "Architecture document does not exist")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for TAL integration points
        tal_indicators = [
            "TRANSACT.TAL",
            "CARDPIN.TAL", 
            "VERIFY_PIN",
            "PROCESS_PIN_ENTRY",
            "TAL procedure",
            "NonStop"
        ]
        
        found_indicators = []
        for indicator in tal_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 4:  # At least 4 indicators should be present
            self.log_test("TAL Code Integration Points", True, 
                         f"TAL integration points identified: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("TAL Code Integration Points", False, 
                         f"Insufficient TAL integration details. Found: {', '.join(found_indicators)}")
            return False
    
    def run_all_tests(self):
        """Run all tests and return results."""
        print("Running HSM Integration Architecture Tests...")
        print("=" * 60)
        
        # Test 1: Architecture document exists
        self.test_architecture_document_exists()
        
        # Test 2: Document comprehensiveness
        self.test_document_comprehensiveness()
        
        # Test 3: Google Cloud HSM integration
        self.test_google_cloud_hsm_integration()
        
        # Test 4: External HSM integration
        self.test_external_hsm_integration()
        
        # Test 5: ISO 9564 compliance
        self.test_iso_9564_compliance()
        
        # Test 6: PIN workflow design
        self.test_pin_workflow_design()
        
        # Test 7: Security architecture
        self.test_security_architecture()
        
        # Test 8: Implementation plan
        self.test_implementation_plan()
        
        # Test 9: Current vulnerability analysis
        self.test_current_pin_vulnerability_analysis()
        
        # Test 10: TAL code integration points
        self.test_tal_code_integration_points()
        
        # Print test results
        print("\nTest Results:")
        print("=" * 60)
        for output in self.test_results["test_output"]:
            print(output)
        
        print(f"\nOverall Result: {'PASS' if self.test_results['tests_passed'] else 'FAIL'}")
        print(f"Criteria Met: {len(self.test_results['criteria_met'])}")
        print(f"Criteria Failed: {len(self.test_results['criteria_failed'])}")
        
        return self.test_results

if __name__ == "__main__":
    tester = TestHSMIntegrationArchitecture()
    results = tester.run_all_tests()
    
    # Output JSON results
    print("\nJSON Results:")
    print("=" * 60)
    print(json.dumps(results, indent=2))