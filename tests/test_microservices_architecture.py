#!/usr/bin/env python3
"""
Test suite to verify microservices architecture acceptance criteria.
This test validates that the microservices architecture document meets all requirements.
"""

import json
import re
import os
import sys
from pathlib import Path

class MicroservicesArchitectureTest:
    def __init__(self):
        self.repo_root = Path(__file__).parent.parent
        self.architecture_doc_path = self.repo_root / "docs" / "microservices-architecture.md"
        self.test_results = {
            "tests_passed": True,
            "test_output": "",
            "criteria_met": [],
            "criteria_failed": []
        }
        
    def run_all_tests(self):
        """Run all acceptance criteria tests"""
        print("=== Microservices Architecture Verification Tests ===\n")
        
        # Test 1: Architecture document exists
        self.test_architecture_document_exists()
        
        # Test 2: Service boundaries defined
        self.test_service_boundaries_defined()
        
        # Test 3: Service responsibilities defined for required services
        self.test_service_responsibilities_defined()
        
        # Test 4: API contracts specified
        self.test_api_contracts_specified()
        
        # Print summary
        self.print_test_summary()
        return self.test_results
    
    def test_architecture_document_exists(self):
        """Test that microservices architecture document exists"""
        print("Test 1: Microservices architecture document exists")
        
        if self.architecture_doc_path.exists():
            print("✓ PASS: Architecture document found at docs/microservices-architecture.md")
            self.test_results["criteria_met"].append("Microservices architecture document created")
            self.log_output("✓ Architecture document exists")
        else:
            print("✗ FAIL: Architecture document not found")
            self.test_results["tests_passed"] = False
            self.test_results["criteria_failed"].append("Microservices architecture document missing")
            self.log_output("✗ Architecture document missing")
        print()
    
    def test_service_boundaries_defined(self):
        """Test that service boundaries are clearly defined"""
        print("Test 2: Service boundaries defined")
        
        if not self.architecture_doc_path.exists():
            print("✗ FAIL: Cannot test service boundaries - document missing")
            self.test_results["tests_passed"] = False
            return
            
        content = self.architecture_doc_path.read_text()
        
        # Check for service boundaries section
        if "## Service Boundaries" in content:
            print("✓ PASS: Service Boundaries section found")
            self.test_results["criteria_met"].append("Service boundaries defined in architecture document")
            self.log_output("✓ Service boundaries section exists")
        else:
            print("✗ FAIL: Service Boundaries section missing")
            self.test_results["tests_passed"] = False
            self.test_results["criteria_failed"].append("Service boundaries not defined")
            self.log_output("✗ Service boundaries section missing")
        
        # Check for bounded context definitions
        bounded_context_pattern = r"Bounded Context.*:"
        bounded_contexts = re.findall(bounded_context_pattern, content)
        
        if len(bounded_contexts) >= 4:  # Expecting at least 4 services
            print(f"✓ PASS: Found {len(bounded_contexts)} bounded contexts defined")
            self.log_output(f"✓ {len(bounded_contexts)} bounded contexts found")
        else:
            print(f"✗ FAIL: Only {len(bounded_contexts)} bounded contexts found, expected at least 4")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ Insufficient bounded contexts: {len(bounded_contexts)}")
        print()
    
    def test_service_responsibilities_defined(self):
        """Test that service responsibilities are defined for required services"""
        print("Test 3: Service responsibilities defined for Authentication, Account, Transaction, Audit services")
        
        if not self.architecture_doc_path.exists():
            print("✗ FAIL: Cannot test service responsibilities - document missing")
            self.test_results["tests_passed"] = False
            return
            
        content = self.architecture_doc_path.read_text()
        
        required_services = [
            "Authentication Service",
            "Account Service", 
            "Transaction Service",
            "Audit Service"
        ]
        
        services_found = []
        services_missing = []
        
        for service in required_services:
            # Check if service is defined with responsibilities
            service_pattern = rf"### \d+\.\s*{re.escape(service)}"
            responsibilities_pattern = rf"{re.escape(service)}.*?\*\*Responsibilities\*\*:(.*?)(?=\*\*|###|##|$)"
            
            if re.search(service_pattern, content):
                responsibilities_match = re.search(responsibilities_pattern, content, re.DOTALL)
                if responsibilities_match and len(responsibilities_match.group(1).strip()) > 50:
                    print(f"✓ PASS: {service} found with detailed responsibilities")
                    services_found.append(service)
                    self.log_output(f"✓ {service} responsibilities defined")
                else:
                    print(f"✗ FAIL: {service} found but responsibilities not detailed enough")
                    services_missing.append(service)
                    self.test_results["tests_passed"] = False
                    self.log_output(f"✗ {service} responsibilities insufficient")
            else:
                print(f"✗ FAIL: {service} not found")
                services_missing.append(service)
                self.test_results["tests_passed"] = False
                self.log_output(f"✗ {service} not found")
        
        if len(services_found) == len(required_services):
            self.test_results["criteria_met"].append("Service responsibilities defined for Authentication, Account, Transaction, Audit services")
        else:
            self.test_results["criteria_failed"].append(f"Service responsibilities missing for: {', '.join(services_missing)}")
        print()
    
    def test_api_contracts_specified(self):
        """Test that API contracts are specified for inter-service communication"""
        print("Test 4: API contracts specified for inter-service communication")
        
        if not self.architecture_doc_path.exists():
            print("✗ FAIL: Cannot test API contracts - document missing")
            self.test_results["tests_passed"] = False
            return
            
        content = self.architecture_doc_path.read_text()
        
        # Check for API contracts section
        if "## API Contracts" in content:
            print("✓ PASS: API Contracts section found")
            self.log_output("✓ API Contracts section exists")
        else:
            print("✗ FAIL: API Contracts section missing")
            self.test_results["tests_passed"] = False
            self.test_results["criteria_failed"].append("API contracts section missing")
            self.log_output("✗ API Contracts section missing")
            return
        
        # Check for service-specific API definitions
        required_api_services = [
            "Authentication Service APIs",
            "Account Service APIs",
            "Transaction Service APIs", 
            "Session Service APIs",
            "Audit Service APIs"
        ]
        
        apis_found = []
        apis_missing = []
        
        for api_service in required_api_services:
            if api_service in content:
                print(f"✓ PASS: {api_service} found")
                apis_found.append(api_service)
                self.log_output(f"✓ {api_service} defined")
            else:
                print(f"✗ FAIL: {api_service} not found")
                apis_missing.append(api_service)
                self.test_results["tests_passed"] = False
                self.log_output(f"✗ {api_service} missing")
        
        # Check for HTTP methods and JSON schemas
        http_methods = ["POST", "GET", "PUT", "DELETE"]
        json_schemas_found = len(re.findall(r'```json', content))
        
        if json_schemas_found >= 10:  # Expecting multiple API examples
            print(f"✓ PASS: Found {json_schemas_found} JSON schema examples")
            self.log_output(f"✓ {json_schemas_found} JSON schemas found")
        else:
            print(f"✗ FAIL: Only {json_schemas_found} JSON schemas found, expected at least 10")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ Insufficient JSON schemas: {json_schemas_found}")
        
        # Check for endpoint definitions
        endpoint_pattern = r'#### (POST|GET|PUT|DELETE) /'
        endpoints = re.findall(endpoint_pattern, content)
        
        if len(endpoints) >= 8:  # Expecting multiple endpoints
            print(f"✓ PASS: Found {len(endpoints)} API endpoints defined")
            self.log_output(f"✓ {len(endpoints)} API endpoints found")
        else:
            print(f"✗ FAIL: Only {len(endpoints)} endpoints found, expected at least 8")
            self.test_results["tests_passed"] = False
            self.log_output(f"✗ Insufficient endpoints: {len(endpoints)}")
        
        if len(apis_found) == len(required_api_services) and json_schemas_found >= 10 and len(endpoints) >= 8:
            self.test_results["criteria_met"].append("API contracts specified for inter-service communication")
        else:
            if "API contracts specified for inter-service communication" not in self.test_results["criteria_failed"]:
                self.test_results["criteria_failed"].append("API contracts incomplete or missing")
        print()
    
    def log_output(self, message):
        """Add message to test output log"""
        self.test_results["test_output"] += message + "\n"
    
    def print_test_summary(self):
        """Print test summary"""
        print("=== Test Summary ===")
        print(f"Overall Result: {'PASS' if self.test_results['tests_passed'] else 'FAIL'}")
        print(f"Criteria Met: {len(self.test_results['criteria_met'])}")
        print(f"Criteria Failed: {len(self.test_results['criteria_failed'])}")
        
        if self.test_results["criteria_met"]:
            print("\n✓ Criteria Met:")
            for criterion in self.test_results["criteria_met"]:
                print(f"  - {criterion}")
        
        if self.test_results["criteria_failed"]:
            print("\n✗ Criteria Failed:")
            for criterion in self.test_results["criteria_failed"]:
                print(f"  - {criterion}")
        print()

def main():
    """Main test execution"""
    test_suite = MicroservicesArchitectureTest()
    results = test_suite.run_all_tests()
    
    # Output JSON results
    print("=== JSON Results ===")
    print(json.dumps(results, indent=2))
    
    # Exit with appropriate code
    sys.exit(0 if results["tests_passed"] else 1)

if __name__ == "__main__":
    main()