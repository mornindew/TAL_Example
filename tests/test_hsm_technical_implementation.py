#!/usr/bin/env python3
"""
Additional technical tests to verify HSM integration implementation details.

This test suite validates technical implementation aspects:
1. Current VERIFY_PIN procedure analysis
2. HSM integration code examples
3. Security boundary enforcement
4. Error handling and fallback procedures
"""

import os
import re
import json
from pathlib import Path

class TestHSMTechnicalImplementation:
    """Test class for HSM technical implementation verification."""
    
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
    
    def test_current_verify_pin_analysis(self):
        """Test that current VERIFY_PIN implementation is properly analyzed."""
        # Check source code
        transact_path = self.src_path / "TRANSACT.TAL"
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not transact_path.exists():
            self.log_test("Current VERIFY_PIN Analysis", False, 
                         "TRANSACT.TAL source file not found")
            return False
        
        if not doc_path.exists():
            self.log_test("Current VERIFY_PIN Analysis", False, 
                         "Architecture document not found")
            return False
        
        with open(transact_path, 'r') as f:
            source_content = f.read()
        
        with open(doc_path, 'r') as f:
            doc_content = f.read()
        
        # Check that current implementation is referenced in documentation
        current_impl_indicators = [
            "plaintext PIN comparison",
            "TANDEM_HSM_VERIFY_PIN",
            "Production: replace with HSM call",
            "entered_pin[i] <> acct_buf.pin_block[i]"
        ]
        
        found_in_doc = []
        for indicator in current_impl_indicators:
            if indicator in doc_content:
                found_in_doc.append(indicator)
        
        # Check that current implementation exists in source
        found_in_source = []
        source_indicators = [
            "VERIFY_PIN",
            "entered_pin[i] <> acct_buf.pin_block[i]",
            "TANDEM_HSM_VERIFY_PIN"
        ]
        
        for indicator in source_indicators:
            if indicator in source_content:
                found_in_source.append(indicator)
        
        if len(found_in_doc) >= 2 and len(found_in_source) >= 2:
            self.log_test("Current VERIFY_PIN Analysis", True, 
                         f"Current implementation properly analyzed. Doc: {found_in_doc}, Source: {found_in_source}")
            return True
        else:
            self.log_test("Current VERIFY_PIN Analysis", False, 
                         f"Insufficient analysis. Doc: {found_in_doc}, Source: {found_in_source}")
            return False
    
    def test_hsm_integration_code_examples(self):
        """Test that HSM integration includes proper code examples."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("HSM Integration Code Examples", False, 
                         "Architecture document not found")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for code examples
        code_indicators = [
            "```tal",
            "HSM_VERIFY_PIN_BLOCK",
            "encrypted_pin_block",
            "pin_reference",
            "verification_result",
            "hsm_status",
            "STATUS_ERR_HSM_FAILURE"
        ]
        
        found_indicators = []
        for indicator in code_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 5:
            self.log_test("HSM Integration Code Examples", True, 
                         f"Proper code examples provided: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("HSM Integration Code Examples", False, 
                         f"Insufficient code examples. Found: {', '.join(found_indicators)}")
            return False
    
    def test_security_boundary_enforcement(self):
        """Test that security boundary enforcement is properly defined."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Security Boundary Enforcement", False, 
                         "Architecture document not found")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for security boundary concepts
        boundary_indicators = [
            "Security Boundary",
            "Application Boundary",
            "HSM Security Boundary", 
            "PIN never decrypted in application memory",
            "All cryptographic operations within HSM",
            "Zero Plaintext Exposure",
            "Cryptographic Isolation"
        ]
        
        found_indicators = []
        for indicator in boundary_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 5:
            self.log_test("Security Boundary Enforcement", True, 
                         f"Security boundaries properly defined: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Security Boundary Enforcement", False, 
                         f"Insufficient security boundary definition. Found: {', '.join(found_indicators)}")
            return False
    
    def test_error_handling_procedures(self):
        """Test that error handling and fallback procedures are defined."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Error Handling Procedures", False, 
                         "Architecture document not found")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for error handling concepts
        error_indicators = [
            "error handling",
            "HSM failure",
            "STATUS_ERR_HSM_FAILURE",
            "fallback procedures",
            "retry logic",
            "HSM hardware failure",
            "rollback procedures"
        ]
        
        found_indicators = []
        for indicator in error_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 4:
            self.log_test("Error Handling Procedures", True, 
                         f"Error handling properly defined: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Error Handling Procedures", False, 
                         f"Insufficient error handling definition. Found: {', '.join(found_indicators)}")
            return False
    
    def test_key_management_architecture(self):
        """Test that key management architecture is properly defined."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Key Management Architecture", False, 
                         "Architecture document not found")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for key management concepts
        key_indicators = [
            "key hierarchy",
            "Master Key",
            "Working Keys",
            "Key Management",
            "key rotation",
            "Key escrow",
            "key derivation"
        ]
        
        found_indicators = []
        for indicator in key_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 5:
            self.log_test("Key Management Architecture", True, 
                         f"Key management properly defined: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Key Management Architecture", False, 
                         f"Insufficient key management definition. Found: {', '.join(found_indicators)}")
            return False
    
    def test_compliance_requirements(self):
        """Test that compliance requirements are properly addressed."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Compliance Requirements", False, 
                         "Architecture document not found")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for compliance concepts
        compliance_indicators = [
            "FIPS 140-2",
            "Common Criteria",
            "ISO 11568",
            "audit trail",
            "compliance monitoring",
            "security event monitoring",
            "tamper detection"
        ]
        
        found_indicators = []
        for indicator in compliance_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 4:
            self.log_test("Compliance Requirements", True, 
                         f"Compliance requirements properly addressed: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Compliance Requirements", False, 
                         f"Insufficient compliance coverage. Found: {', '.join(found_indicators)}")
            return False
    
    def test_performance_considerations(self):
        """Test that performance considerations are addressed."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Performance Considerations", False, 
                         "Architecture document not found")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for performance concepts
        performance_indicators = [
            "performance",
            "latency",
            "Network latency",
            "Performance testing",
            "performance monitoring",
            "High availability",
            "Load balancing"
        ]
        
        found_indicators = []
        for indicator in performance_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 3:
            self.log_test("Performance Considerations", True, 
                         f"Performance considerations addressed: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Performance Considerations", False, 
                         f"Insufficient performance considerations. Found: {', '.join(found_indicators)}")
            return False
    
    def test_migration_strategy(self):
        """Test that migration strategy is properly defined."""
        doc_path = self.docs_path / "hsm-integration-architecture.md"
        
        if not doc_path.exists():
            self.log_test("Migration Strategy", False, 
                         "Architecture document not found")
            return False
        
        with open(doc_path, 'r') as f:
            content = f.read()
        
        # Check for migration concepts
        migration_indicators = [
            "migration",
            "Data migration",
            "PIN data to HSM",
            "migration existing PIN data",
            "rollback procedures",
            "Go-Live",
            "deployment"
        ]
        
        found_indicators = []
        for indicator in migration_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        if len(found_indicators) >= 4:
            self.log_test("Migration Strategy", True, 
                         f"Migration strategy properly defined: {', '.join(found_indicators)}")
            return True
        else:
            self.log_test("Migration Strategy", False, 
                         f"Insufficient migration strategy. Found: {', '.join(found_indicators)}")
            return False
    
    def run_all_tests(self):
        """Run all technical tests and return results."""
        print("Running HSM Technical Implementation Tests...")
        print("=" * 60)
        
        # Test 1: Current VERIFY_PIN analysis
        self.test_current_verify_pin_analysis()
        
        # Test 2: HSM integration code examples
        self.test_hsm_integration_code_examples()
        
        # Test 3: Security boundary enforcement
        self.test_security_boundary_enforcement()
        
        # Test 4: Error handling procedures
        self.test_error_handling_procedures()
        
        # Test 5: Key management architecture
        self.test_key_management_architecture()
        
        # Test 6: Compliance requirements
        self.test_compliance_requirements()
        
        # Test 7: Performance considerations
        self.test_performance_considerations()
        
        # Test 8: Migration strategy
        self.test_migration_strategy()
        
        # Print test results
        print("\nTechnical Test Results:")
        print("=" * 60)
        for output in self.test_results["test_output"]:
            print(output)
        
        print(f"\nOverall Result: {'PASS' if self.test_results['tests_passed'] else 'FAIL'}")
        print(f"Additional Criteria Met: {len(self.test_results['criteria_met'])}")
        print(f"Additional Criteria Failed: {len(self.test_results['criteria_failed'])}")
        
        return self.test_results

if __name__ == "__main__":
    tester = TestHSMTechnicalImplementation()
    results = tester.run_all_tests()
    
    # Output JSON results
    print("\nJSON Results:")
    print("=" * 60)
    print(json.dumps(results, indent=2))