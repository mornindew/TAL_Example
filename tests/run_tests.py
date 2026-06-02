#!/usr/bin/env python3
"""
Test runner for observability requirements verification.
"""

import sys
import unittest
from pathlib import Path

# Add the tests directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

# Import test modules
from test_observability_requirements import TestObservabilityRequirements, TestDocumentationQuality

def run_tests():
    """Run all tests and return results."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestObservabilityRequirements))
    suite.addTests(loader.loadTestsFromTestCase(TestDocumentationQuality))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
    result = runner.run(suite)
    
    return result

if __name__ == '__main__':
    result = run_tests()
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)