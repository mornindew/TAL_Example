#!/usr/bin/env python3
"""
Acceptance Criteria Verification Tests
Tests that verify all acceptance criteria for the credential scanning task are met.
"""

import unittest
import json
import os
from credential_scanner import CredentialScanner

class AcceptanceCriteriaTest(unittest.TestCase):
    """Test cases to verify all acceptance criteria are met."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Read the README.md content
        with open('README.md', 'r') as f:
            self.readme_content = f.read()
        
        # Initialize scanner
        self.scanner = CredentialScanner()
    
    def test_complete_inventory_with_line_numbers_created(self):
        """
        ACCEPTANCE CRITERIA 1: Complete inventory of hardcoded credentials created with line numbers and risk assessment
        """
        # Scan for all credentials
        all_credentials = self.scanner.scan_all_credentials(self.readme_content)
        
        # Verify we found credentials (should be 9 total: 3 PINs + 3 Account IDs + 3 Balances)
        self.assertGreaterEqual(len(all_credentials), 9, "Should find at least 9 credentials")
        
        # Verify each credential has required fields for complete inventory
        for credential in all_credentials:
            # Line numbers are present
            self.assertIn('line_number', credential, "Each credential must have line number")
            self.assertIsInstance(credential['line_number'], int, "Line number must be integer")
            self.assertGreater(credential['line_number'], 0, "Line number must be positive")
            
            # Risk assessment is present
            self.assertIn('risk_level', credential, "Each credential must have risk assessment")
            self.assertIn(credential['risk_level'], ['HIGH', 'MEDIUM', 'LOW'], "Risk level must be valid")
            
            # Complete identification information
            self.assertIn('value', credential, "Each credential must have value")
            self.assertIn('type', credential, "Each credential must have type")
            self.assertIn('context', credential, "Each credential must have context")
            self.assertIn('description', credential, "Each credential must have description")
        
        # Verify specific high-risk credentials are found
        pin_credentials = [c for c in all_credentials if c['type'] == 'PIN']
        self.assertEqual(len(pin_credentials), 3, "Should find exactly 3 PIN credentials")
        
        pin_values = [c['value'] for c in pin_credentials]
        self.assertIn('1234', pin_values, "Should find PIN 1234")
        self.assertIn('5678', pin_values, "Should find PIN 5678") 
        self.assertIn('9999', pin_values, "Should find PIN 9999")
        
        # Verify account IDs are found
        account_credentials = [c for c in all_credentials if c['type'] == 'ACCOUNT_ID']
        self.assertEqual(len(account_credentials), 3, "Should find exactly 3 account ID credentials")
        
        account_values = [c['value'] for c in account_credentials]
        self.assertIn('ACC-1004', account_values, "Should find account ACC-1004")
        self.assertIn('ACC-2081', account_values, "Should find account ACC-2081")
        self.assertIn('ACC-5530', account_values, "Should find account ACC-5530")
        
        print("✅ ACCEPTANCE CRITERIA 1 PASSED: Complete inventory with line numbers and risk assessment created")
    
    def test_security_violation_report_generated(self):
        """
        ACCEPTANCE CRITERIA 2: Security violation report generated documenting each credential exposure
        """
        # Generate security report
        report = self.scanner.generate_security_report(self.readme_content)
        
        # Verify report structure and content
        self.assertIn('scan_timestamp', report, "Report must have timestamp")
        self.assertIn('total_violations', report, "Report must have total violation count")
        self.assertIn('credentials_found', report, "Report must list all credentials found")
        self.assertIn('risk_summary', report, "Report must have risk summary")
        self.assertIn('type_summary', report, "Report must have type summary")
        self.assertIn('recommendations', report, "Report must have recommendations")
        self.assertIn('compliance_status', report, "Report must have compliance status")
        
        # Verify violation documentation
        self.assertGreaterEqual(report['total_violations'], 9, "Should document at least 9 violations")
        
        # Verify each credential exposure is documented
        credentials = report['credentials_found']
        for credential in credentials:
            self.assertIn('value', credential, "Each violation must document the exposed value")
            self.assertIn('type', credential, "Each violation must document the credential type")
            self.assertIn('context', credential, "Each violation must document the context")
            self.assertIn('line_number', credential, "Each violation must document the line number")
            self.assertIn('risk_level', credential, "Each violation must document the risk level")
            self.assertIn('description', credential, "Each violation must have description")
        
        # Verify risk assessment breakdown
        risk_summary = report['risk_summary']
        self.assertIn('HIGH', risk_summary, "Report must categorize HIGH risk violations")
        self.assertIn('MEDIUM', risk_summary, "Report must categorize MEDIUM risk violations") 
        self.assertIn('LOW', risk_summary, "Report must categorize LOW risk violations")
        
        # Verify high-risk violations are properly identified
        self.assertEqual(risk_summary['HIGH'], 3, "Should identify 3 HIGH risk violations (PINs)")
        self.assertEqual(risk_summary['MEDIUM'], 3, "Should identify 3 MEDIUM risk violations (Account IDs)")
        self.assertEqual(risk_summary['LOW'], 3, "Should identify 3 LOW risk violations (Balances)")
        
        # Verify compliance status reflects severity
        self.assertEqual(report['compliance_status'], 'FAILED', "Compliance status should be FAILED due to HIGH risk violations")
        
        # Verify recommendations are provided
        recommendations = report['recommendations']
        self.assertGreater(len(recommendations), 0, "Report must provide recommendations")
        
        # Check for critical recommendations
        rec_text = ' '.join(recommendations).upper()
        self.assertIn('PIN', rec_text, "Recommendations must address PIN violations")
        self.assertIn('CRITICAL', rec_text, "Recommendations must indicate critical priority")
        
        print("✅ ACCEPTANCE CRITERIA 2 PASSED: Security violation report generated documenting each credential exposure")
    
    def test_output_files_created(self):
        """
        Verify that the required output files are created with proper content.
        """
        # Check that security violation report JSON exists
        self.assertTrue(os.path.exists('security_violation_report.json'), "security_violation_report.json must be created")
        
        # Verify JSON report content
        with open('security_violation_report.json', 'r') as f:
            json_report = json.load(f)
        
        self.assertGreaterEqual(json_report['total_violations'], 9, "JSON report should document at least 9 violations")
        self.assertEqual(len(json_report['credentials_found']), json_report['total_violations'], "Credentials list should match total count")
        
        # Check that credential inventory markdown exists
        self.assertTrue(os.path.exists('CREDENTIAL_INVENTORY.md'), "CREDENTIAL_INVENTORY.md must be created")
        
        # Verify inventory content
        with open('CREDENTIAL_INVENTORY.md', 'r') as f:
            inventory_content = f.read()
        
        # Should contain key sections
        self.assertIn('Hardcoded Credentials Inventory Report', inventory_content, "Inventory should have proper title")
        self.assertIn('HIGH RISK VIOLATIONS', inventory_content, "Inventory should categorize high risk violations")
        self.assertIn('MEDIUM RISK VIOLATIONS', inventory_content, "Inventory should categorize medium risk violations")
        self.assertIn('LOW RISK VIOLATIONS', inventory_content, "Inventory should categorize low risk violations")
        
        # Should contain specific credentials
        self.assertIn('1234', inventory_content, "Inventory should document PIN 1234")
        self.assertIn('5678', inventory_content, "Inventory should document PIN 5678")
        self.assertIn('9999', inventory_content, "Inventory should document PIN 9999")
        self.assertIn('ACC-1004', inventory_content, "Inventory should document account ACC-1004")
        self.assertIn('ACC-2081', inventory_content, "Inventory should document account ACC-2081")
        self.assertIn('ACC-5530', inventory_content, "Inventory should document account ACC-5530")
        
        # Should contain line numbers (in table format)
        self.assertIn('| 176 |', inventory_content, "Inventory should reference line numbers in table")
        self.assertIn('| 177 |', inventory_content, "Inventory should reference line numbers in table")
        self.assertIn('| 178 |', inventory_content, "Inventory should reference line numbers in table")
        
        print("✅ OUTPUT FILES VERIFIED: All required output files created with proper content")
    
    def test_comprehensive_credential_detection(self):
        """
        Verify that the scanner comprehensively detects all types of hardcoded credentials.
        """
        all_credentials = self.scanner.scan_all_credentials(self.readme_content)
        
        # Group by type
        by_type = {}
        for cred in all_credentials:
            cred_type = cred['type']
            if cred_type not in by_type:
                by_type[cred_type] = []
            by_type[cred_type].append(cred)
        
        # Verify all expected types are detected
        self.assertIn('PIN', by_type, "Should detect PIN credentials")
        self.assertIn('ACCOUNT_ID', by_type, "Should detect account ID credentials")
        self.assertIn('BALANCE', by_type, "Should detect balance credentials")
        
        # Verify counts
        self.assertEqual(len(by_type['PIN']), 3, "Should detect exactly 3 PINs")
        self.assertEqual(len(by_type['ACCOUNT_ID']), 3, "Should detect exactly 3 account IDs")
        self.assertEqual(len(by_type['BALANCE']), 3, "Should detect exactly 3 balances")
        
        # Verify risk levels are appropriate
        for pin in by_type['PIN']:
            self.assertEqual(pin['risk_level'], 'HIGH', "PINs should be HIGH risk")
        
        for account in by_type['ACCOUNT_ID']:
            self.assertEqual(account['risk_level'], 'MEDIUM', "Account IDs should be MEDIUM risk")
        
        for balance in by_type['BALANCE']:
            self.assertEqual(balance['risk_level'], 'LOW', "Balances should be LOW risk")
        
        print("✅ COMPREHENSIVE DETECTION VERIFIED: All credential types properly detected and classified")

if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)