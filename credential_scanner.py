#!/usr/bin/env python3
"""
Credential Scanner for Documentation Security Audit
Systematically scans README.md for hardcoded credentials and security violations.
"""

import re
import json
from typing import List, Dict
from datetime import datetime

class CredentialScanner:
    """Scanner class for identifying hardcoded credentials in documentation."""
    
    def scan_for_pins(self, content: str) -> List[Dict]:
        """Scan content for hardcoded PINs."""
        pins = []
        lines = content.split('\n')
        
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
                            'risk_level': 'HIGH',
                            'description': f'Hardcoded PIN {pin_candidate} for account holder {account_holder}'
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
                    'risk_level': 'MEDIUM',
                    'description': f'Hardcoded account ID {account_value} for {context}'
                })
        
        return accounts
    
    def scan_for_balances(self, content: str) -> List[Dict]:
        """Scan content for hardcoded account balances."""
        balances = []
        lines = content.split('\n')
        
        # Scan for monetary amounts in account data
        money_pattern = r'\$[\d,]+\.\d{2}'
        for line_num, line in enumerate(lines, 1):
            if 'ACC-' in line and '$' in line:
                matches = re.finditer(money_pattern, line)
                for match in matches:
                    amount = match.group(0)
                    parts = [part.strip() for part in line.split('|')]
                    context = parts[2] if len(parts) > 2 else 'Unknown'
                    
                    balances.append({
                        'value': amount,
                        'type': 'BALANCE',
                        'context': context,
                        'line_number': line_num,
                        'risk_level': 'LOW',
                        'description': f'Exposed account balance {amount} for {context}'
                    })
        
        return balances
    
    def scan_all_credentials(self, content: str) -> List[Dict]:
        """Scan content for all types of credentials."""
        all_credentials = []
        
        # Combine all scans
        all_credentials.extend(self.scan_for_pins(content))
        all_credentials.extend(self.scan_for_account_ids(content))
        all_credentials.extend(self.scan_for_balances(content))
        
        # Sort by line number for better reporting
        all_credentials.sort(key=lambda x: x['line_number'])
        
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
            recommendations.append("CRITICAL: Remove all hardcoded PINs immediately - these create immediate security compliance violations")
        if risk_counts['MEDIUM'] > 0:
            recommendations.append("HIGH: Replace account IDs with placeholder values (e.g., ACC-XXXX)")
        if risk_counts['LOW'] > 0:
            recommendations.append("MEDIUM: Consider masking balance information in documentation (e.g., $X,XXX.XX)")
        
        recommendations.extend([
            "Implement automated credential scanning in CI/CD pipeline",
            "Use environment variables or secure vaults for sensitive data in actual deployments",
            "Regular security audits of all documentation",
            "Establish security review process for documentation updates",
            "Create sanitized demo data that doesn't expose real credentials"
        ])
        
        return {
            'scan_timestamp': datetime.now().isoformat(),
            'total_violations': len(all_credentials),
            'credentials_found': all_credentials,
            'risk_summary': risk_counts,
            'type_summary': type_counts,
            'recommendations': recommendations,
            'compliance_status': 'FAILED' if risk_counts['HIGH'] > 0 else 'WARNING' if risk_counts['MEDIUM'] > 0 else 'PASSED'
        }

def main():
    """Main function to run the credential scan and generate reports."""
    print("🔍 Starting credential scan of README.md...")
    
    # Read the README.md file
    try:
        with open('README.md', 'r') as f:
            content = f.read()
    except FileNotFoundError:
        print("❌ ERROR: README.md not found")
        return 1
    
    # Initialize scanner and run scan
    scanner = CredentialScanner()
    report = scanner.generate_security_report(content)
    
    # Print summary to console
    print(f"\n📊 SECURITY SCAN RESULTS")
    print(f"{'='*50}")
    print(f"Total violations found: {report['total_violations']}")
    print(f"Compliance status: {report['compliance_status']}")
    print(f"\nRisk breakdown:")
    for risk_level, count in report['risk_summary'].items():
        if count > 0:
            print(f"  {risk_level}: {count} violations")
    
    print(f"\nViolation types:")
    for violation_type, count in report['type_summary'].items():
        print(f"  {violation_type}: {count} instances")
    
    # Print detailed findings
    print(f"\n🚨 DETAILED FINDINGS")
    print(f"{'='*50}")
    for cred in report['credentials_found']:
        risk_emoji = "🔴" if cred['risk_level'] == 'HIGH' else "🟡" if cred['risk_level'] == 'MEDIUM' else "🟢"
        print(f"{risk_emoji} Line {cred['line_number']}: {cred['description']}")
        print(f"   Type: {cred['type']}, Risk: {cred['risk_level']}, Value: {cred['value']}")
        print()
    
    # Print recommendations
    print(f"💡 RECOMMENDATIONS")
    print(f"{'='*50}")
    for i, rec in enumerate(report['recommendations'], 1):
        print(f"{i}. {rec}")
    
    # Save detailed report to JSON
    with open('security_violation_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: security_violation_report.json")
    
    # Return appropriate exit code
    return 1 if report['compliance_status'] == 'FAILED' else 0

if __name__ == '__main__':
    exit(main())