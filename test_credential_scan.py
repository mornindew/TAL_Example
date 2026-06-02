#!/usr/bin/env python3
"""
Test suite for credential scanning functionality.
Tests verify that all hardcoded credentials are properly identified and cataloged.
"""

import unittest
import re
from typing import List, Dict, Tuple

class CredentialScanTest(unittest.TestCase):
    """Test cases for credential scanning and security violation detection."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Read the README.md content for testing
        with open('README.md', 'r') as f:
            self.readme_content = f.read()
        
        # Expected credentials that should be detected
        self.expected_pins = [
            {'value': '1234', 'context': 'John K. Martinez', 'type': 'PIN'},
            {'value': '5678', 'context': 'Sarah L. Chen', 'type': 'PIN'},
            {'value': '9999', 'context': 'Demo Corp LLC', 'type': 'PIN'}
        ]
        
        self.expected_accounts = [
            {'value': 'ACC-1004', 'context': 'John K. Martinez', 'type': 'ACCOUNT_ID'},
            {'value': 'ACC-2081', 'context': 'Sarah L. Chen', 'type': 'ACCOUNT_ID'},
            {'value': 'ACC-5530', 'context': 'Demo Corp LLC', 'type': 'ACCOUNT_ID'}
        ]
    
    def test_pin_detection_fails_initially(self):
        """Test that PIN detection functionality exists and finds all PINs."""
        # This test should fail initially since we haven't implemented the scanner
        scanner = CredentialScanner()
        detected_pins = scanner.scan_for_pins(self.readme_content)
        
        # Should detect all 3 PINs
        self.assertEqual(len(detected_pins), 3)
        
        # Verify each expected PIN is found
        detected_values = [pin['value'] for pin in detected_pins]
        for expected_pin in self.expected_pins:
            self.assertIn(expected_pin['value'], detected_values)
    
    def test_account_detection_fails_initially(self):
        """Test that account ID detection functionality exists."""
        scanner = CredentialScanner()
        detected_accounts = scanner.scan_for_account_ids(self.readme_content)
        
        # Should detect all 3 account IDs
        self.assertEqual(len(detected_accounts), 3)
        
        # Verify each expected account is found
        detected_values = [acc['value'] for acc in detected_accounts]
        for expected_account in self.expected_accounts:
            self.assertIn(expected_account['value'], detected_values)
    
    def test_line_number_tracking_fails_initially(self):
        """Test that line numbers are correctly tracked for each credential."""
        scanner = CredentialScanner()
        all_credentials = scanner.scan_all_credentials(self.readme_content)
        
        # Each credential should have a line number
        for credential in all_credentials:
            self.assertIn('line_number', credential)
            self.assertIsInstance(credential['line_number'], int)
            self.assertGreater(credential['line_number'], 0)
    
    def test_risk_assessment_fails_initially(self):
        """Test that risk assessment is performed for each credential."""
        scanner = CredentialScanner()
        all_credentials = scanner.scan_all_credentials(self.readme_content)
        
        # Each credential should have a risk level
        valid_risk_levels = ['HIGH', 'MEDIUM', 'LOW']
        for credential in all_credentials:
            self.assertIn('risk_level', credential)
            self.assertIn(credential['risk_level'], valid_risk_levels)
    
    def test_security_report_generation_fails_initially(self):
        """Test that a comprehensive security report can be generated."""
        scanner = CredentialScanner()
        report = scanner.generate_security_report(self.readme_content)
        
        # Report should contain required sections
        self.assertIn('total_violations', report)
        self.assertIn('credentials_found', report)
        self.assertIn('risk_summary', report)
        self.assertIn('recommendations', report)
        
        # Should find at least 6 violations (3 PINs + 3 account IDs)
        self.assertGreaterEqual(report['total_violations'], 6)

class CredentialScanner:
    """Scanner class for identifying hardcoded credentials in documentation."""
    
    def scan_for_pins(self, content: str) -> List[Dict]:
        """Scan content for hardcoded PINs."""
        pins = []
        lines = content.split('\n')
        
        # Look for 4-digit PINs in the demo account data table
        pin_pattern = r'\b(\d{4})\b'
        
        for line_num, line in enumerate(lines, 1):
            # Look for lines that contain account data with PINs (contain ACC- and end with | XXXX |)
            if 'ACC-' in line and '|' in line:
                # Split by | and look at the last meaningful column (PIN)
                parts = [part.strip() for part in line.split('|')]
                if len(parts) >= 6:  # Should have: empty, ACC-XXXX, Name, Type, Balance, PIN, empty
                    pin_candidate = parts[5]  # PIN is in the 6th column (index 5)
                    if re.match(r'^\d{4}$', pin_candidate):
                        account_holder = parts[2]  # Name is in the 3rd column (index 2)
                        
                        pins.append({
                            'value': pin_candidate,
                            'type': 'PIN',
                            'context': account_holder,
                            'line_number': line_num,
                            'risk_level': 'HIGH'  # PINs are always high risk
                        })
        
        return pins
    
    def scan_for_account_ids(self, content: str) -> List[Dict]:
        """Scan content for hardcoded account IDs."""
        accounts = []
        lines = content.split('\n')
        
        # Look for account IDs in format ACC-XXXX
        account_pattern = r'\b(ACC-\d+)\b'
        
        for line_num, line in enumerate(lines, 1):
            matches = re.finditer(account_pattern, line)
            for match in matches:
                account_value = match.group(1)
                # Extract context (account holder name) from the same line
                parts = [part.strip() for part in line.split('|')]
                context = parts[2] if len(parts) > 2 else 'Unknown'  # Name is in 3rd column
                
                accounts.append({
                    'value': account_value,
                    'type': 'ACCOUNT_ID',
                    'context': context,
                    'line_number': line_num,
                    'risk_level': 'MEDIUM'  # Account IDs are medium risk
                })
        
        return accounts
    
    def scan_all_credentials(self, content: str) -> List[Dict]:
        """Scan content for all types of credentials."""
        all_credentials = []
        
        # Combine PIN and account ID scans
        all_credentials.extend(self.scan_for_pins(content))
        all_credentials.extend(self.scan_for_account_ids(content))
        
        # Look for other sensitive information
        lines = content.split('\n')
        
        # Scan for monetary amounts (could be sensitive)
        money_pattern = r'\$[\d,]+\.\d{2}'
        for line_num, line in enumerate(lines, 1):
            if 'ACC-' in line and '$' in line:
                matches = re.finditer(money_pattern, line)
                for match in matches:
                    amount = match.group(0)
                    parts = [part.strip() for part in line.split('|')]
                    context = parts[2] if len(parts) > 2 else 'Unknown'
                    
                    all_credentials.append({
                        'value': amount,
                        'type': 'BALANCE',
                        'context': context,
                        'line_number': line_num,
                        'risk_level': 'LOW'  # Balance info is lower risk but still sensitive
                    })
        
        return all_credentials
    
    def generate_security_report(self, content: str) -> Dict:
        """Generate a comprehensive security violation report."""
        all_credentials = self.scan_all_credentials(content)
        
        # Count violations by type and risk level
        type_counts = {}
        risk_counts = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        
        for cred in all_credentials:
            cred_type = cred['type']
            risk_level = cred['risk_level']
            
            type_counts[cred_type] = type_counts.get(cred_type, 0) + 1
            risk_counts[risk_level] += 1
        
        # Generate recommendations based on findings
        recommendations = []
        if risk_counts['HIGH'] > 0:
            recommendations.append("CRITICAL: Remove all hardcoded PINs immediately")
        if risk_counts['MEDIUM'] > 0:
            recommendations.append("HIGH: Replace account IDs with placeholder values")
        if risk_counts['LOW'] > 0:
            recommendations.append("MEDIUM: Consider masking balance information in documentation")
        
        recommendations.extend([
            "Implement credential scanning in CI/CD pipeline",
            "Use environment variables or secure vaults for sensitive data",
            "Regular security audits of documentation"
        ])
        
        return {
            'total_violations': len(all_credentials),
            'credentials_found': all_credentials,
            'risk_summary': risk_counts,
            'type_summary': type_counts,
            'recommendations': recommendations
        }

if __name__ == '__main__':
    unittest.main()