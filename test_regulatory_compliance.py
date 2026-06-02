#!/usr/bin/env python3
"""
Test suite to verify regulatory compliance requirements for cloud migration.
This test validates all acceptance criteria for the regulatory compliance documentation.
"""

import os
import re
import json
from pathlib import Path

class RegulatoryComplianceTest:
    def __init__(self):
        self.test_results = {
            "tests_passed": True,
            "test_output": "",
            "criteria_met": [],
            "criteria_failed": []
        }
        self.compliance_doc_path = "docs/regulatory-compliance-requirements.md"
        
    def run_all_tests(self):
        """Run all compliance verification tests"""
        print("Running Regulatory Compliance Verification Tests...")
        print("=" * 60)
        
        # Test 1: Verify regulatory compliance document exists
        self.test_compliance_document_exists()
        
        # Test 2: Verify banking requirements are documented
        self.test_banking_requirements_documented()
        
        # Test 3: Verify PCI-DSS requirements mapping
        self.test_pci_dss_mapping()
        
        # Test 4: Verify ISO 9564 requirements mapping
        self.test_iso_9564_mapping()
        
        # Test 5: Verify banking regulation requirements
        self.test_banking_regulation_requirements()
        
        # Test 6: Verify compliance validation checklist
        self.test_compliance_checklist()
        
        # Test 7: Verify architecture component mapping
        self.test_architecture_mapping()
        
        return self.test_results
    
    def test_compliance_document_exists(self):
        """Test that regulatory compliance document is created"""
        print("Test 1: Verifying regulatory compliance document exists...")
        
        if os.path.exists(self.compliance_doc_path):
            print("✓ Regulatory compliance document found")
            self.test_results["criteria_met"].append("Regulatory compliance document created")
            self.log_output("✓ Regulatory compliance document exists at docs/regulatory-compliance-requirements.md")
        else:
            print("✗ Regulatory compliance document not found")
            self.test_results["criteria_failed"].append("Regulatory compliance document not found")
            self.test_results["tests_passed"] = False
            self.log_output("✗ Regulatory compliance document missing")
    
    def test_banking_requirements_documented(self):
        """Test that banking requirements are properly documented"""
        print("\nTest 2: Verifying banking requirements documentation...")
        
        if not os.path.exists(self.compliance_doc_path):
            self.test_results["criteria_failed"].append("Cannot verify banking requirements - document missing")
            self.test_results["tests_passed"] = False
            return
        
        with open(self.compliance_doc_path, 'r') as f:
            content = f.read()
        
        banking_requirements = [
            "SOX (Sarbanes-Oxley Act)",
            "GLBA (Gramm-Leach-Bliley Act)", 
            "FFIEC (Federal Financial Institutions Examination Council)",
            "Basel III",
            "GDPR (General Data Protection Regulation)"
        ]
        
        missing_requirements = []
        for requirement in banking_requirements:
            if requirement in content:
                print(f"✓ {requirement} documented")
            else:
                print(f"✗ {requirement} missing")
                missing_requirements.append(requirement)
        
        if not missing_requirements:
            self.test_results["criteria_met"].append("Banking requirements documented")
            self.log_output("✓ All banking requirements properly documented")
        else:
            self.test_results["criteria_failed"].append(f"Missing banking requirements: {missing_requirements}")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ Missing banking requirements: {missing_requirements}")
    
    def test_pci_dss_mapping(self):
        """Test that PCI-DSS requirements are mapped to architecture"""
        print("\nTest 3: Verifying PCI-DSS requirements mapping...")
        
        if not os.path.exists(self.compliance_doc_path):
            self.test_results["criteria_failed"].append("Cannot verify PCI-DSS mapping - document missing")
            self.test_results["tests_passed"] = False
            return
        
        with open(self.compliance_doc_path, 'r') as f:
            content = f.read()
        
        pci_requirements = [
            "PCI-DSS 3.4 - Encryption of Cardholder Data",
            "PCI-DSS 8.2 - User Authentication", 
            "PCI-DSS 10.1 - Audit Trails",
            "PCI-DSS 11.4 - Network Security Testing",
            "PCI-DSS 12.1 - Security Policy"
        ]
        
        architecture_components = [
            "CARDPIN.TAL",
            "DBACCESS.TAL", 
            "SESSION.TAL",
            "ATMSVR.TAL",
            "LOGGER.TAL",
            "TRANSACT.TAL"
        ]
        
        missing_pci = []
        missing_mapping = []
        
        for requirement in pci_requirements:
            if requirement in content:
                print(f"✓ {requirement} documented")
            else:
                print(f"✗ {requirement} missing")
                missing_pci.append(requirement)
        
        for component in architecture_components:
            if component in content and "Architecture Mapping" in content:
                print(f"✓ {component} mapped to requirements")
            else:
                missing_mapping.append(component)
        
        if not missing_pci and not missing_mapping:
            self.test_results["criteria_met"].append("PCI-DSS requirements mapped to architecture")
            self.log_output("✓ PCI-DSS requirements properly mapped to architecture components")
        else:
            if missing_pci:
                self.test_results["criteria_failed"].append(f"Missing PCI-DSS requirements: {missing_pci}")
            if missing_mapping:
                self.test_results["criteria_failed"].append(f"Missing architecture mapping: {missing_mapping}")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ PCI-DSS mapping incomplete - missing requirements: {missing_pci}, missing mapping: {missing_mapping}")
    
    def test_iso_9564_mapping(self):
        """Test that ISO 9564 requirements are mapped to architecture"""
        print("\nTest 4: Verifying ISO 9564 requirements mapping...")
        
        if not os.path.exists(self.compliance_doc_path):
            self.test_results["criteria_failed"].append("Cannot verify ISO 9564 mapping - document missing")
            self.test_results["tests_passed"] = False
            return
        
        with open(self.compliance_doc_path, 'r') as f:
            content = f.read()
        
        iso_requirements = [
            "ISO 9564-1 - PIN Verification",
            "ISO 9564-2 - PIN Encipherment",
            "Hardware Security Module Requirements",
            "PIN block encryption",
            "key management"
        ]
        
        missing_iso = []
        
        for requirement in iso_requirements:
            if requirement in content:
                print(f"✓ {requirement} documented")
            else:
                print(f"✗ {requirement} missing")
                missing_iso.append(requirement)
        
        # Check for specific architecture mapping
        cardpin_mapping = "CARDPIN.TAL" in content and "PIN verification" in content
        hsm_integration = "HSM" in content and "FIPS 140-2" in content
        
        if not missing_iso and cardpin_mapping and hsm_integration:
            self.test_results["criteria_met"].append("ISO 9564 requirements mapped to architecture")
            self.log_output("✓ ISO 9564 requirements properly mapped to architecture components")
        else:
            self.test_results["criteria_failed"].append(f"ISO 9564 mapping incomplete: {missing_iso}")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ ISO 9564 mapping incomplete - missing: {missing_iso}")
    
    def test_banking_regulation_requirements(self):
        """Test that banking regulation requirements are comprehensive"""
        print("\nTest 5: Verifying banking regulation requirements...")
        
        if not os.path.exists(self.compliance_doc_path):
            self.test_results["criteria_failed"].append("Cannot verify banking regulations - document missing")
            self.test_results["tests_passed"] = False
            return
        
        with open(self.compliance_doc_path, 'r') as f:
            content = f.read()
        
        regulation_sections = [
            "Data Residency and Sovereignty",
            "Encryption Requirements", 
            "Audit Trail Requirements",
            "Access Control Requirements"
        ]
        
        missing_sections = []
        
        for section in regulation_sections:
            if section in content:
                print(f"✓ {section} section documented")
            else:
                print(f"✗ {section} section missing")
                missing_sections.append(section)
        
        # Check for specific requirements
        encryption_check = "AES-256" in content and "TLS 1.3" in content
        audit_check = "immutable logs" in content and "tamper-evident" in content
        access_check = "RBAC" in content and "Multi-Factor Authentication" in content
        
        if not missing_sections and encryption_check and audit_check and access_check:
            self.test_results["criteria_met"].append("Banking regulation requirements documented")
            self.log_output("✓ Banking regulation requirements comprehensively documented")
        else:
            self.test_results["criteria_failed"].append(f"Banking regulation requirements incomplete: {missing_sections}")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ Banking regulation requirements incomplete - missing: {missing_sections}")
    
    def test_compliance_checklist(self):
        """Test that compliance validation checklist is created"""
        print("\nTest 6: Verifying compliance validation checklist...")
        
        if not os.path.exists(self.compliance_doc_path):
            self.test_results["criteria_failed"].append("Cannot verify checklist - document missing")
            self.test_results["tests_passed"] = False
            return
        
        with open(self.compliance_doc_path, 'r') as f:
            content = f.read()
        
        checklist_sections = [
            "Compliance Validation Checklist",
            "Pre-Migration Assessment",
            "PCI-DSS Compliance Validation",
            "ISO 9564 PIN Security Validation", 
            "Banking Regulation Compliance",
            "Data Residency and Sovereignty",
            "Encryption Implementation",
            "Audit Trail Implementation",
            "Access Control Implementation",
            "Cloud Security Configuration",
            "Testing and Validation",
            "Go-Live Preparation"
        ]
        
        missing_checklist = []
        
        for section in checklist_sections:
            if section in content:
                print(f"✓ {section} checklist section found")
            else:
                print(f"✗ {section} checklist section missing")
                missing_checklist.append(section)
        
        # Count checklist items (look for checkbox patterns)
        checkbox_pattern = r'- \[ \]'
        checkboxes = re.findall(checkbox_pattern, content)
        checkbox_count = len(checkboxes)
        
        print(f"Found {checkbox_count} checklist items")
        
        if not missing_checklist and checkbox_count >= 50:  # Expect comprehensive checklist
            self.test_results["criteria_met"].append("Compliance validation checklist created for cloud deployment")
            self.log_output(f"✓ Comprehensive compliance validation checklist created with {checkbox_count} items")
        else:
            self.test_results["criteria_failed"].append(f"Compliance checklist incomplete: {missing_checklist}")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ Compliance checklist incomplete - missing sections: {missing_checklist}, items: {checkbox_count}")
    
    def test_architecture_mapping(self):
        """Test that architecture components are properly mapped"""
        print("\nTest 7: Verifying architecture component mapping...")
        
        if not os.path.exists(self.compliance_doc_path):
            self.test_results["criteria_failed"].append("Cannot verify architecture mapping - document missing")
            self.test_results["tests_passed"] = False
            return
        
        with open(self.compliance_doc_path, 'r') as f:
            content = f.read()
        
        architecture_components = [
            "ATMSVR.TAL - Main Server Process",
            "CARDPIN.TAL - Card and PIN Processing",
            "TRANSACT.TAL - Transaction Processing", 
            "DBACCESS.TAL - Database Access Layer",
            "TMF transaction Management",
            "Enscribe Database System",
            "NonStop Platform Integration"
        ]
        
        missing_components = []
        
        for component in architecture_components:
            if component in content:
                print(f"✓ {component} mapped")
            else:
                print(f"✗ {component} mapping missing")
                missing_components.append(component)
        
        # Check for cloud implementation mapping
        cloud_mapping = "Cloud Implementation" in content and "cloud provider" in content.lower()
        
        if not missing_components and cloud_mapping:
            self.test_results["criteria_met"].append("Architecture components mapped to compliance requirements")
            self.log_output("✓ Architecture components properly mapped to compliance requirements")
        else:
            self.test_results["criteria_failed"].append(f"Architecture mapping incomplete: {missing_components}")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ Architecture mapping incomplete - missing: {missing_components}")
    
    def log_output(self, message):
        """Add message to test output log"""
        self.test_results["test_output"] += message + "\n"

def main():
    """Main test execution function"""
    test_suite = RegulatoryComplianceTest()
    results = test_suite.run_all_tests()
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    if results["tests_passed"]:
        print("✓ ALL TESTS PASSED")
        print(f"✓ Criteria Met: {len(results['criteria_met'])}")
        for criterion in results["criteria_met"]:
            print(f"  - {criterion}")
    else:
        print("✗ SOME TESTS FAILED")
        print(f"✓ Criteria Met: {len(results['criteria_met'])}")
        for criterion in results["criteria_met"]:
            print(f"  - {criterion}")
        print(f"✗ Criteria Failed: {len(results['criteria_failed'])}")
        for criterion in results["criteria_failed"]:
            print(f"  - {criterion}")
    
    # Output JSON results
    print("\nJSON RESULTS:")
    print(json.dumps(results, indent=2))
    
    return results

if __name__ == "__main__":
    main()