#!/usr/bin/env python3
"""
Acceptance Criteria Verification Script for Security Remediation Plan
"""

import os
import re
import json
from typing import List, Dict, Tuple

class AcceptanceCriteriaVerifier:
    """Verifies that the security remediation plan meets all acceptance criteria"""
    
    def __init__(self, plan_path: str = "docs/security-remediation-plan.md"):
        self.plan_path = plan_path
        self.plan_content = ""
        self.results = {
            "tests_passed": True,
            "test_output": "",
            "criteria_met": [],
            "criteria_failed": []
        }
        
        # Load the document
        if os.path.exists(plan_path):
            with open(plan_path, 'r') as f:
                self.plan_content = f.read()
        else:
            self.results["tests_passed"] = False
            self.results["criteria_failed"].append("Security remediation plan document not found")
    
    def verify_prioritized_vulnerability_list(self) -> bool:
        """Verify that security remediation plan created with prioritized vulnerability list"""
        criterion = "Security remediation plan created with prioritized vulnerability list"
        
        checks = [
            ("Document exists and is comprehensive", len(self.plan_content) > 5000),
            ("Contains vulnerability identification section", "Critical Vulnerabilities Identified" in self.plan_content),
            ("Has Priority 1 Critical vulnerabilities", re.search(r"Priority 1.*Critical", self.plan_content, re.IGNORECASE)),
            ("Has Priority 2 High vulnerabilities", re.search(r"Priority 2.*High", self.plan_content, re.IGNORECASE)),
            ("Has Priority 3 Medium vulnerabilities", re.search(r"Priority 3.*Medium", self.plan_content, re.IGNORECASE)),
            ("Contains Plaintext PIN Storage vulnerability", "Plaintext PIN Storage" in self.plan_content),
            ("Contains Missing Data Encryption vulnerability", "Missing Data Encryption" in self.plan_content),
            ("Contains Insufficient Audit Logging vulnerability", "Insufficient Audit Logging" in self.plan_content),
            ("Contains Weak Access Controls vulnerability", "Weak Access Controls" in self.plan_content),
            ("Includes risk level assessments", "Risk Level" in self.plan_content),
            ("Includes regulatory impact assessments", "Regulatory Impact" in self.plan_content),
            ("Includes business impact assessments", "Business Impact" in self.plan_content),
            ("References PCI-DSS compliance", "PCI-DSS" in self.plan_content),
            ("References ISO 9564 compliance", "ISO 9564" in self.plan_content),
            ("Contains prioritized remediation plan", "Prioritized Remediation Plan" in self.plan_content),
            ("Has implementation phases", "Phase 1" in self.plan_content and "Phase 2" in self.plan_content),
            ("Includes timeline with weeks", re.search(r"Week.*Milestone.*Deliverable", self.plan_content, re.DOTALL))
        ]
        
        passed_checks = []
        failed_checks = []
        
        for check_name, check_result in checks:
            if check_result:
                passed_checks.append(check_name)
            else:
                failed_checks.append(check_name)
        
        if len(failed_checks) == 0:
            self.results["criteria_met"].append(criterion)
            self.results["test_output"] += f"✓ {criterion}\n"
            for check in passed_checks:
                self.results["test_output"] += f"  ✓ {check}\n"
            return True
        else:
            self.results["criteria_failed"].append(criterion)
            self.results["test_output"] += f"✗ {criterion}\n"
            for check in failed_checks:
                self.results["test_output"] += f"  ✗ {check}\n"
            for check in passed_checks:
                self.results["test_output"] += f"  ✓ {check}\n"
            return False
    
    def verify_hsm_integration_strategy(self) -> bool:
        """Verify that HSM integration strategy documented for PIN verification replacement"""
        criterion = "HSM integration strategy documented for PIN verification replacement"
        
        checks = [
            ("Contains HSM Integration Strategy section", "HSM Integration Strategy" in self.plan_content),
            ("Specifies Hardware Security Module selection", "Hardware Security Module Selection" in self.plan_content),
            ("Recommends Thales payShield HSM", "Thales payShield" in self.plan_content),
            ("Mentions FIPS 140-2 certification", "FIPS 140-2" in self.plan_content),
            ("Contains PIN Verification Replacement section", "PIN Verification Replacement" in self.plan_content),
            ("Shows current insecure implementation", "Current Implementation (INSECURE)" in self.plan_content),
            ("Shows secure HSM implementation", "Secure HSM Implementation" in self.plan_content),
            ("Contains VERIFY_PIN procedure", "VERIFY_PIN" in self.plan_content),
            ("Contains TANDEM_HSM_VERIFY_PIN call", "TANDEM_HSM_VERIFY_PIN" in self.plan_content),
            ("Mentions ISO-0 PIN block format", "ISO-0 PIN block" in self.plan_content),
            ("Mentions PIN verification value", "PIN verification value" in self.plan_content),
            ("Contains Key Management Architecture", "Key Management Architecture" in self.plan_content),
            ("Specifies Master Keys management", "Master Keys" in self.plan_content),
            ("Specifies Working Keys management", "Working Keys" in self.plan_content),
            ("Includes Key Rotation procedures", "Key Rotation" in self.plan_content),
            ("Includes Key Backup procedures", "Key Backup" in self.plan_content),
            ("Contains PIN Block Format Migration", "PIN Block Format Migration" in self.plan_content),
            ("Shows TAL code examples", "```tal" in self.plan_content),
            ("Includes technical implementation details", "encrypted_pin_block" in self.plan_content and "hsm_status" in self.plan_content)
        ]
        
        passed_checks = []
        failed_checks = []
        
        for check_name, check_result in checks:
            if check_result:
                passed_checks.append(check_name)
            else:
                failed_checks.append(check_name)
        
        if len(failed_checks) == 0:
            self.results["criteria_met"].append(criterion)
            self.results["test_output"] += f"✓ {criterion}\n"
            for check in passed_checks:
                self.results["test_output"] += f"  ✓ {check}\n"
            return True
        else:
            self.results["criteria_failed"].append(criterion)
            self.results["test_output"] += f"✗ {criterion}\n"
            for check in failed_checks:
                self.results["test_output"] += f"  ✗ {check}\n"
            for check in passed_checks:
                self.results["test_output"] += f"  ✓ {check}\n"
            return False
    
    def verify_data_encryption_requirements(self) -> bool:
        """Verify that data encryption requirements specified for cloud migration"""
        criterion = "Data encryption requirements specified for cloud migration"
        
        checks = [
            ("Contains Data Encryption Requirements section", "Data Encryption Requirements" in self.plan_content),
            ("Specifies Data at Rest Encryption", "Data at Rest Encryption" in self.plan_content),
            ("Specifies Data in Transit Encryption", "Data in Transit Encryption" in self.plan_content),
            ("Includes Database Encryption requirements", "Database Encryption" in self.plan_content),
            ("Includes File System Encryption requirements", "File System Encryption" in self.plan_content),
            ("Includes Sensitive Field Encryption", "Sensitive Field Encryption" in self.plan_content),
            ("Specifies AES-256 encryption", "AES-256" in self.plan_content),
            ("Specifies TLS 1.3 for transit", "TLS 1.3" in self.plan_content),
            ("Mentions AES-256-GCM algorithm", "AES-256-GCM" in self.plan_content),
            ("Mentions AES-256-CBC algorithm", "AES-256-CBC" in self.plan_content),
            ("Includes HMAC-SHA256 for integrity", "HMAC-SHA256" in self.plan_content),
            ("Contains Cloud Migration Encryption Strategy", "Cloud Migration Encryption Strategy" in self.plan_content),
            ("Includes Data Classification", "Data Classification" in self.plan_content),
            ("Defines Highly Sensitive data class", "Highly Sensitive" in self.plan_content),
            ("Defines Sensitive data class", "Sensitive" in self.plan_content),
            ("Defines Internal data class", "Internal" in self.plan_content),
            ("Defines Public data class", "Public" in self.plan_content),
            ("Contains Encryption Requirements by Classification", "Encryption Requirements by Classification" in self.plan_content),
            ("Specifies SOC 2 Type II requirement", "SOC 2 Type II" in self.plan_content),
            ("Specifies PCI-DSS Level 1 Service Provider", "PCI-DSS Level 1" in self.plan_content),
            ("Mentions Customer-managed keys", "Customer-managed keys" in self.plan_content),
            ("Includes Data Residency requirements", "Data Residency" in self.plan_content),
            ("Includes Backup Encryption requirements", "Backup Encryption" in self.plan_content),
            ("Shows enhanced account record structure", "account_rec_secure" in self.plan_content),
            ("Includes NonStop SQL/MX TDE", "NonStop SQL/MX" in self.plan_content),
            ("Mentions Guardian file encryption", "Guardian file encryption" in self.plan_content),
            ("Includes DUKPT key management", "DUKPT key management" in self.plan_content)
        ]
        
        passed_checks = []
        failed_checks = []
        
        for check_name, check_result in checks:
            if check_result:
                passed_checks.append(check_name)
            else:
                failed_checks.append(check_name)
        
        if len(failed_checks) == 0:
            self.results["criteria_met"].append(criterion)
            self.results["test_output"] += f"✓ {criterion}\n"
            for check in passed_checks:
                self.results["test_output"] += f"  ✓ {check}\n"
            return True
        else:
            self.results["criteria_failed"].append(criterion)
            self.results["test_output"] += f"✗ {criterion}\n"
            for check in failed_checks:
                self.results["test_output"] += f"  ✗ {check}\n"
            for check in passed_checks:
                self.results["test_output"] += f"  ✓ {check}\n"
            return False
    
    def verify_all_criteria(self) -> Dict:
        """Verify all acceptance criteria and return results"""
        if not self.plan_content:
            self.results["tests_passed"] = False
            return self.results
        
        # Verify each criterion
        criterion1_passed = self.verify_prioritized_vulnerability_list()
        criterion2_passed = self.verify_hsm_integration_strategy()
        criterion3_passed = self.verify_data_encryption_requirements()
        
        # Overall result
        self.results["tests_passed"] = criterion1_passed and criterion2_passed and criterion3_passed
        
        # Add summary
        total_criteria = 3
        passed_criteria = len(self.results["criteria_met"])
        failed_criteria = len(self.results["criteria_failed"])
        
        self.results["test_output"] += f"\n{'='*60}\n"
        self.results["test_output"] += f"ACCEPTANCE CRITERIA VERIFICATION SUMMARY\n"
        self.results["test_output"] += f"{'='*60}\n"
        self.results["test_output"] += f"Total Criteria: {total_criteria}\n"
        self.results["test_output"] += f"Criteria Met: {passed_criteria}\n"
        self.results["test_output"] += f"Criteria Failed: {failed_criteria}\n"
        self.results["test_output"] += f"Success Rate: {(passed_criteria/total_criteria*100):.1f}%\n"
        
        if self.results["tests_passed"]:
            self.results["test_output"] += f"\n🎉 ALL ACCEPTANCE CRITERIA VERIFIED SUCCESSFULLY!\n"
        else:
            self.results["test_output"] += f"\n❌ Some acceptance criteria failed verification.\n"
        
        return self.results

def main():
    """Main verification function"""
    verifier = AcceptanceCriteriaVerifier()
    results = verifier.verify_all_criteria()
    
    # Print results to console
    print(results["test_output"])
    
    # Save results to JSON file
    with open("verification_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    # Return appropriate exit code
    return 0 if results["tests_passed"] else 1

if __name__ == "__main__":
    exit(main())