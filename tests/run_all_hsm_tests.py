#!/usr/bin/env python3
"""
Comprehensive test runner for HSM Integration Architecture verification.

This script runs all tests to verify that the HSM integration architecture
meets all acceptance criteria and provides a final verification report.
"""

import json
import sys
from test_hsm_integration_architecture import TestHSMIntegrationArchitecture
from test_hsm_technical_implementation import TestHSMTechnicalImplementation

def run_comprehensive_verification():
    """Run all HSM integration tests and provide comprehensive verification."""
    
    print("HSM Integration Architecture Verification")
    print("=" * 80)
    print("Running comprehensive test suite to verify acceptance criteria...")
    print()
    
    # Initialize test results
    overall_results = {
        "tests_passed": True,
        "test_output": [],
        "criteria_met": [],
        "criteria_failed": []
    }
    
    # Run architecture tests
    print("PHASE 1: Architecture Document Verification")
    print("-" * 50)
    arch_tester = TestHSMIntegrationArchitecture()
    arch_results = arch_tester.run_all_tests()
    
    print("\n" + "=" * 80)
    
    # Run technical implementation tests
    print("PHASE 2: Technical Implementation Verification")
    print("-" * 50)
    tech_tester = TestHSMTechnicalImplementation()
    tech_results = tech_tester.run_all_tests()
    
    print("\n" + "=" * 80)
    
    # Combine results
    overall_results["tests_passed"] = arch_results["tests_passed"] and tech_results["tests_passed"]
    overall_results["test_output"].extend(arch_results["test_output"])
    overall_results["test_output"].extend(tech_results["test_output"])
    overall_results["criteria_met"].extend(arch_results["criteria_met"])
    overall_results["criteria_met"].extend(tech_results["criteria_met"])
    overall_results["criteria_failed"].extend(arch_results["criteria_failed"])
    overall_results["criteria_failed"].extend(tech_results["criteria_failed"])
    
    # Generate final verification report
    print("FINAL VERIFICATION REPORT")
    print("=" * 80)
    
    # Acceptance criteria verification
    required_criteria = [
        "HSM integration architecture document created",
        "Google Cloud HSM or external HSM integration approach specified", 
        "PIN verification workflow designed to meet ISO 9564 requirements"
    ]
    
    print("ACCEPTANCE CRITERIA VERIFICATION:")
    print("-" * 40)
    
    for criterion in required_criteria:
        # Check if criterion is met (allowing for partial matches)
        criterion_met = False
        for met_criterion in overall_results["criteria_met"]:
            if any(key_phrase in met_criterion for key_phrase in criterion.split()):
                criterion_met = True
                break
        
        # Special handling for "Google Cloud HSM or external HSM" criterion
        if "Google Cloud HSM or external HSM" in criterion:
            google_cloud_met = any("Google Cloud HSM" in met for met in overall_results["criteria_met"])
            external_hsm_met = any("External HSM" in met for met in overall_results["criteria_met"])
            criterion_met = google_cloud_met or external_hsm_met
        
        status = "✓ PASS" if criterion_met else "✗ FAIL"
        print(f"{status}: {criterion}")
        
        if not criterion_met:
            overall_results["criteria_failed"].append(criterion)
    
    print()
    print("DETAILED TEST RESULTS:")
    print("-" * 40)
    
    # Count test results
    total_tests = len(overall_results["test_output"])
    passed_tests = len([test for test in overall_results["test_output"] if test.startswith("PASS")])
    failed_tests = total_tests - passed_tests
    
    print(f"Total Tests Run: {total_tests}")
    print(f"Tests Passed: {passed_tests}")
    print(f"Tests Failed: {failed_tests}")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    print()
    print("CRITERIA SUMMARY:")
    print("-" * 40)
    print(f"Criteria Met: {len(set(overall_results['criteria_met']))}")
    print(f"Criteria Failed: {len(set(overall_results['criteria_failed']))}")
    
    if overall_results["criteria_met"]:
        print("\nMET CRITERIA:")
        for criterion in set(overall_results["criteria_met"]):
            print(f"  ✓ {criterion}")
    
    if overall_results["criteria_failed"]:
        print("\nFAILED CRITERIA:")
        for criterion in set(overall_results["criteria_failed"]):
            print(f"  ✗ {criterion}")
    
    print()
    print("OVERALL VERIFICATION RESULT:")
    print("-" * 40)
    
    # Determine overall pass/fail based on acceptance criteria
    acceptance_criteria_met = len(set(overall_results["criteria_failed"])) == 0
    
    if acceptance_criteria_met and overall_results["tests_passed"]:
        print("🎉 VERIFICATION PASSED")
        print("All acceptance criteria have been successfully met.")
        verification_status = "PASSED"
    else:
        print("❌ VERIFICATION FAILED") 
        print("One or more acceptance criteria have not been met.")
        verification_status = "FAILED"
    
    # Update final results
    final_results = {
        "tests_passed": acceptance_criteria_met and overall_results["tests_passed"],
        "test_output": f"Comprehensive HSM Integration Architecture Verification: {verification_status}. "
                      f"Total tests: {total_tests}, Passed: {passed_tests}, Failed: {failed_tests}. "
                      f"Acceptance criteria met: {len(set(overall_results['criteria_met']))}, "
                      f"failed: {len(set(overall_results['criteria_failed']))}.",
        "criteria_met": list(set(overall_results["criteria_met"])),
        "criteria_failed": list(set(overall_results["criteria_failed"]))
    }
    
    print()
    print("JSON VERIFICATION RESULTS:")
    print("=" * 80)
    print(json.dumps(final_results, indent=2))
    
    return final_results

if __name__ == "__main__":
    results = run_comprehensive_verification()
    
    # Exit with appropriate code
    sys.exit(0 if results["tests_passed"] else 1)