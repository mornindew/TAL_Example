#!/usr/bin/env python3
"""
Test suite to verify that all acceptance criteria are met for the
TAL domain boundaries and service contracts analysis.

Acceptance Criteria:
1. Service boundary map created showing responsibilities of each microservice
2. API contracts defined for inter-service communication
3. Data flow diagrams created showing service dependencies
"""

import os
import yaml
import json
import re
from pathlib import Path

class AcceptanceCriteriaValidator:
    def __init__(self, repo_root):
        self.repo_root = Path(repo_root)
        self.results = {
            "tests_passed": True,
            "test_output": [],
            "criteria_met": [],
            "criteria_failed": []
        }
    
    def log(self, message):
        """Log test output"""
        print(message)
        self.results["test_output"].append(message)
    
    def fail_criterion(self, criterion, reason):
        """Mark a criterion as failed"""
        self.results["tests_passed"] = False
        self.results["criteria_failed"].append(f"{criterion}: {reason}")
        self.log(f"❌ FAILED: {criterion} - {reason}")
    
    def pass_criterion(self, criterion):
        """Mark a criterion as passed"""
        self.results["criteria_met"].append(criterion)
        self.log(f"✅ PASSED: {criterion}")
    
    def test_service_boundary_map(self):
        """Test Criterion 1: Service boundary map created showing responsibilities of each microservice"""
        self.log("\n=== Testing Service Boundary Map ===")
        
        # Check if service boundary analysis document exists
        boundary_doc = self.repo_root / "docs" / "service_boundary_analysis.md"
        if not boundary_doc.exists():
            self.fail_criterion("Service boundary map", "service_boundary_analysis.md not found")
            return
        
        content = boundary_doc.read_text()
        
        # Expected services based on TAL modules
        expected_services = [
            "Account Management Service",
            "Transaction Processing Service", 
            "Session Management Service",
            "Audit and Logging Service",
            "Hardware Interface Service"
        ]
        
        services_found = 0
        for service in expected_services:
            if service in content:
                services_found += 1
                self.log(f"  ✓ Found service: {service}")
            else:
                self.log(f"  ✗ Missing service: {service}")
        
        # Check for service responsibilities - count actual occurrences
        responsibility_patterns = [
            r"\*\*Primary Responsibilities:\*\*",
            r"\*\*Data Ownership:\*\*",
            r"\*\*Key APIs:\*\*",
            r"\*\*Source Module:\*\*"
        ]
        
        responsibilities_found = 0
        for pattern in responsibility_patterns:
            matches = len(re.findall(pattern, content))
            responsibilities_found += matches
            self.log(f"  Found {matches} instances of {pattern}")
        
        # Check for service boundary map section
        has_boundary_map = "Service Boundary Map" in content
        has_service_characteristics = "Service Characteristics" in content or "API Contracts for Inter-Service Communication" in content
        
        self.log(f"  Service Boundary Map section: {has_boundary_map}")
        self.log(f"  Service characteristics/contracts: {has_service_characteristics}")
        self.log(f"  Total services found: {services_found}/5")
        self.log(f"  Total responsibility sections: {responsibilities_found}")
        
        # We expect at least 5 services and multiple responsibility sections (at least 15 total across all services)
        if (services_found >= 5 and responsibilities_found >= 15 and 
            has_boundary_map and has_service_characteristics):
            self.pass_criterion("Service boundary map created showing responsibilities of each microservice")
        else:
            self.fail_criterion("Service boundary map", 
                f"Requirements not met: {services_found}/5 services, {responsibilities_found} responsibility sections, boundary_map={has_boundary_map}, characteristics={has_service_characteristics}")
    
    def test_api_contracts(self):
        """Test Criterion 2: API contracts defined for inter-service communication"""
        self.log("\n=== Testing API Contracts ===")
        
        # Check if API contracts document exists
        api_doc = self.repo_root / "docs" / "api_contracts.yaml"
        if not api_doc.exists():
            self.fail_criterion("API contracts", "api_contracts.yaml not found")
            return
        
        try:
            with open(api_doc, 'r') as f:
                api_spec = yaml.safe_load(f)
        except Exception as e:
            self.fail_criterion("API contracts", f"Invalid YAML: {e}")
            return
        
        # Validate OpenAPI structure
        required_sections = ['openapi', 'info', 'paths', 'components']
        missing_sections = [section for section in required_sections if section not in api_spec]
        
        if missing_sections:
            self.fail_criterion("API contracts", f"Missing OpenAPI sections: {missing_sections}")
            return
        
        # Check for service-specific API endpoints
        paths = api_spec.get('paths', {})
        expected_endpoints = [
            '/accounts/{accountId}/balance',  # Account Management
            '/transactions/withdrawal',        # Transaction Processing
            '/sessions',                      # Session Management
            '/hardware/card',                 # Hardware Interface
            '/audit/events'                   # Audit Service
        ]
        
        endpoints_found = 0
        for endpoint in expected_endpoints:
            if endpoint in paths:
                endpoints_found += 1
                self.log(f"  ✓ Found endpoint: {endpoint}")
            else:
                # Check for parameterized endpoints
                found_variant = False
                for path in paths.keys():
                    if endpoint.replace('{accountId}', '{') in path or endpoint in path:
                        found_variant = True
                        endpoints_found += 1
                        self.log(f"  ✓ Found endpoint variant: {path}")
                        break
                if not found_variant:
                    self.log(f"  ✗ Missing endpoint: {endpoint}")
        
        # Check for request/response schemas
        components = api_spec.get('components', {})
        schemas = components.get('schemas', {})
        
        expected_schemas = [
            'AccountBalance', 'TransactionResult', 'Session', 
            'CardData', 'AuditEvent', 'Error'
        ]
        
        schemas_found = sum(1 for schema in expected_schemas if schema in schemas)
        self.log(f"  Found {schemas_found}/{len(expected_schemas)} expected schemas")
        
        # Check for HTTP methods and response codes
        has_methods = any(
            method in ['get', 'post', 'put', 'delete'] 
            for path_spec in paths.values() 
            for method in path_spec.keys()
        )
        
        self.log(f"  Has HTTP methods: {has_methods}")
        self.log(f"  Total endpoints: {len(paths)}")
        
        if endpoints_found >= 4 and schemas_found >= 4 and has_methods:
            self.pass_criterion("API contracts defined for inter-service communication")
        else:
            self.fail_criterion("API contracts", 
                f"Incomplete: {endpoints_found}/5 endpoints, {schemas_found}/6 schemas, methods={has_methods}")
    
    def test_data_flow_diagrams(self):
        """Test Criterion 3: Data flow diagrams created showing service dependencies"""
        self.log("\n=== Testing Data Flow Diagrams ===")
        
        # Check if data flow document exists
        flow_doc = self.repo_root / "docs" / "data_flow_diagrams.md"
        if not flow_doc.exists():
            self.fail_criterion("Data flow diagrams", "data_flow_diagrams.md not found")
            return
        
        content = flow_doc.read_text()
        
        # Check for required diagram sections
        required_sections = [
            "Service Dependency Graph",
            "Primary Transaction Flow", 
            "Data Flow Patterns",
            "Service Communication Patterns"
        ]
        
        sections_found = 0
        for section in required_sections:
            if section in content:
                sections_found += 1
                self.log(f"  ✓ Found section: {section}")
            else:
                self.log(f"  ✗ Missing section: {section}")
        
        # Check for Mermaid diagrams
        mermaid_diagrams = len(re.findall(r'```mermaid', content))
        self.log(f"  Found {mermaid_diagrams} Mermaid diagrams")
        
        # Check for service dependencies
        dependency_patterns = [
            r"depends on:",
            r"Service Dependencies",
            r"Critical Path",
            r"Synchronous.*Asynchronous"
        ]
        
        dependency_info = sum(1 for pattern in dependency_patterns if re.search(pattern, content))
        self.log(f"  Found {dependency_info} dependency information patterns")
        
        # Check for data flow descriptions
        flow_patterns = [
            r"Transaction Flow",
            r"Data.*Service",
            r"Request.*Response",
            r"Event.*Driven"
        ]
        
        flow_descriptions = sum(1 for pattern in flow_patterns if re.search(pattern, content, re.IGNORECASE))
        self.log(f"  Found {flow_descriptions} flow description patterns")
        
        if (sections_found >= 3 and mermaid_diagrams >= 2 and 
            dependency_info >= 2 and flow_descriptions >= 2):
            self.pass_criterion("Data flow diagrams created showing service dependencies")
        else:
            self.fail_criterion("Data flow diagrams", 
                f"Incomplete: {sections_found}/4 sections, {mermaid_diagrams} diagrams, {dependency_info} dependency info, {flow_descriptions} flow descriptions")
    
    def test_implementation_completeness(self):
        """Test overall implementation completeness"""
        self.log("\n=== Testing Implementation Completeness ===")
        
        # Check for test suite
        test_file = self.repo_root / "tests" / "test_service_boundaries.tal"
        if test_file.exists():
            self.log("  ✓ Found TAL test suite")
        else:
            self.log("  ✗ Missing TAL test suite")
        
        # Check for service analyzer
        analyzer_file = self.repo_root / "src" / "SERVICE_ANALYZER.TAL"
        if analyzer_file.exists():
            self.log("  ✓ Found service analyzer implementation")
        else:
            self.log("  ✗ Missing service analyzer")
        
        # Check for summary document
        summary_file = self.repo_root / "docs" / "microservice_decomposition_summary.md"
        if summary_file.exists():
            self.log("  ✓ Found implementation summary")
        else:
            self.log("  ✗ Missing implementation summary")
        
        # Check for validation script
        validation_script = self.repo_root / "validate_implementation.sh"
        if validation_script.exists():
            self.log("  ✓ Found validation script")
        else:
            self.log("  ✗ Missing validation script")
    
    def run_all_tests(self):
        """Run all acceptance criteria tests"""
        self.log("Starting acceptance criteria validation...")
        
        self.test_service_boundary_map()
        self.test_api_contracts()
        self.test_data_flow_diagrams()
        self.test_implementation_completeness()
        
        # Final summary
        self.log(f"\n=== FINAL RESULTS ===")
        self.log(f"Tests passed: {self.results['tests_passed']}")
        self.log(f"Criteria met: {len(self.results['criteria_met'])}")
        self.log(f"Criteria failed: {len(self.results['criteria_failed'])}")
        
        if self.results['tests_passed']:
            self.log("🎉 ALL ACCEPTANCE CRITERIA MET!")
        else:
            self.log("❌ Some acceptance criteria not met")
            for failure in self.results['criteria_failed']:
                self.log(f"   - {failure}")
        
        return self.results

def main():
    """Main test execution"""
    repo_root = os.getcwd()
    validator = AcceptanceCriteriaValidator(repo_root)
    results = validator.run_all_tests()
    
    # Output JSON results
    print("\n" + "="*50)
    print("JSON RESULTS:")
    print(json.dumps(results, indent=2))
    
    # Exit with appropriate code
    exit(0 if results['tests_passed'] else 1)

if __name__ == "__main__":
    main()