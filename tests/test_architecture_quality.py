#!/usr/bin/env python3
"""
Additional quality tests for microservices architecture document.
This validates the depth and completeness of the architecture design.
"""

import json
import re
import sys
from pathlib import Path

class ArchitectureQualityTest:
    def __init__(self):
        self.repo_root = Path(__file__).parent.parent
        self.architecture_doc_path = self.repo_root / "docs" / "microservices-architecture.md"
        
    def run_quality_tests(self):
        """Run quality validation tests"""
        print("=== Architecture Quality Validation ===\n")
        
        if not self.architecture_doc_path.exists():
            print("✗ FAIL: Architecture document not found")
            return False
            
        content = self.architecture_doc_path.read_text()
        
        # Test 1: Document structure and completeness
        self.test_document_structure(content)
        
        # Test 2: Service design quality
        self.test_service_design_quality(content)
        
        # Test 3: API contract completeness
        self.test_api_contract_completeness(content)
        
        # Test 4: Architecture patterns and best practices
        self.test_architecture_patterns(content)
        
        return True
    
    def test_document_structure(self, content):
        """Test document has proper structure"""
        print("Quality Test 1: Document Structure")
        
        required_sections = [
            "## Overview",
            "## Service Boundaries", 
            "## API Contracts",
            "## Service Communication Patterns",
            "## Data Consistency",
            "## Security Considerations",
            "## Deployment and Infrastructure",
            "## Migration Strategy"
        ]
        
        for section in required_sections:
            if section in content:
                print(f"✓ PASS: {section} section found")
            else:
                print(f"✗ FAIL: {section} section missing")
        print()
    
    def test_service_design_quality(self, content):
        """Test quality of service design"""
        print("Quality Test 2: Service Design Quality")
        
        # Check for DDD concepts
        ddd_concepts = [
            "Bounded Context",
            "Domain-Driven Design",
            "business capabilities",
            "Core Entities",
            "Key Operations"
        ]
        
        for concept in ddd_concepts:
            if concept in content:
                print(f"✓ PASS: {concept} mentioned")
            else:
                print(f"✗ WARN: {concept} not explicitly mentioned")
        
        # Check service count and naming
        service_pattern = r"### \d+\.\s*(\w+\s+Service)"
        services = re.findall(service_pattern, content)
        print(f"✓ INFO: Found {len(services)} services: {', '.join(services)}")
        
        # Check for TAL source mapping
        tal_mappings = re.findall(r"\*\*TAL Source\*\*: `(\w+\.TAL)`", content)
        print(f"✓ INFO: Found {len(tal_mappings)} TAL source mappings")
        print()
    
    def test_api_contract_completeness(self, content):
        """Test API contract completeness"""
        print("Quality Test 3: API Contract Completeness")
        
        # Check for HTTP methods
        http_methods = ["POST", "GET", "PUT", "DELETE"]
        for method in http_methods:
            method_count = len(re.findall(rf"#### {method} /", content))
            print(f"✓ INFO: Found {method_count} {method} endpoints")
        
        # Check for request/response schemas
        json_blocks = len(re.findall(r'```json', content))
        print(f"✓ INFO: Found {json_blocks} JSON schema examples")
        
        # Check for error handling
        if "error" in content.lower() or "status" in content.lower():
            print("✓ PASS: Error handling considerations mentioned")
        else:
            print("✗ WARN: Error handling not explicitly addressed")
        print()
    
    def test_architecture_patterns(self, content):
        """Test for architecture patterns and best practices"""
        print("Quality Test 4: Architecture Patterns")
        
        patterns = [
            ("Saga Pattern", "distributed transaction management"),
            ("Two-Phase Commit", "ACID properties"),
            ("mTLS", "service security"),
            ("JWT", "authentication"),
            ("Circuit Breaker", "resilience"),
            ("Event Sourcing", "audit trail"),
            ("CQRS", "read/write separation")
        ]
        
        for pattern, description in patterns:
            if pattern in content:
                print(f"✓ PASS: {pattern} pattern mentioned")
            else:
                print(f"✗ INFO: {pattern} pattern not mentioned")
        
        # Check for non-functional requirements
        nfr_topics = [
            "Security",
            "Performance", 
            "Scalability",
            "Monitoring",
            "Observability",
            "Deployment"
        ]
        
        for topic in nfr_topics:
            if topic.lower() in content.lower():
                print(f"✓ PASS: {topic} considerations included")
            else:
                print(f"✗ WARN: {topic} not addressed")
        print()

def main():
    """Main test execution"""
    test_suite = ArchitectureQualityTest()
    test_suite.run_quality_tests()

if __name__ == "__main__":
    main()