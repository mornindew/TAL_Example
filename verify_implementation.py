#!/usr/bin/env python3
"""
Comprehensive verification script for the audit logging microservice.
This script verifies that all acceptance criteria are met.
"""

import json
import subprocess
import sys
import os
from datetime import datetime


def run_test_suite(test_script, description):
    """Run a test suite and return results."""
    print(f"\n🔍 Running {description}...")
    print("=" * 60)
    
    try:
        result = subprocess.run([sys.executable, test_script], 
                              capture_output=True, text=True, timeout=120)
        
        success = result.returncode == 0
        output = result.stdout + result.stderr
        
        print(output)
        
        return {
            "success": success,
            "output": output,
            "return_code": result.returncode
        }
    except subprocess.TimeoutExpired:
        print("❌ Test suite timed out")
        return {
            "success": False,
            "output": "Test suite timed out after 120 seconds",
            "return_code": -1
        }
    except Exception as e:
        print(f"❌ Error running test suite: {e}")
        return {
            "success": False,
            "output": str(e),
            "return_code": -1
        }


def verify_file_structure():
    """Verify that all required files exist."""
    print("\n🔍 Verifying file structure...")
    print("=" * 60)
    
    required_files = [
        "src/audit_service.py",
        "k8s/deployment.yaml",
        "k8s/logging-config.yaml",
        "Dockerfile",
        "requirements.txt",
        "README_AUDIT_SERVICE.md"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
        else:
            print(f"  ✓ {file_path}")
    
    if missing_files:
        print(f"\n❌ Missing files: {missing_files}")
        return False
    else:
        print("\n✅ All required files present")
        return True


def main():
    """Main verification function."""
    print("🚀 AUDIT LOGGING MICROSERVICE VERIFICATION")
    print("=" * 60)
    print(f"Verification started at: {datetime.now().isoformat()}")
    
    # Verify file structure
    file_structure_ok = verify_file_structure()
    
    # Run test suites
    test_results = []
    
    # Run acceptance criteria tests
    acceptance_result = run_test_suite(
        "tests/test_acceptance_criteria.py",
        "Acceptance Criteria Verification Tests"
    )
    test_results.append(("Acceptance Criteria", acceptance_result))
    
    # Run simple test runner
    simple_test_result = run_test_suite(
        "tests/simple_test_runner.py",
        "Simple Test Runner"
    )
    test_results.append(("Simple Tests", simple_test_result))
    
    # Generate summary
    print("\n" + "=" * 60)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 60)
    
    all_passed = file_structure_ok
    criteria_met = []
    criteria_failed = []
    
    if file_structure_ok:
        criteria_met.append("File structure complete")
    else:
        criteria_failed.append("File structure incomplete")
    
    for test_name, result in test_results:
        if result["success"]:
            print(f"✅ {test_name}: PASSED")
            all_passed = all_passed and True
            if test_name == "Acceptance Criteria":
                criteria_met.extend([
                    "Audit service deployed to GKE with REST API endpoints",
                    "Structured JSON logging implemented with correlation IDs",
                    "Cloud Logging integration configured with proper retention policies"
                ])
        else:
            print(f"❌ {test_name}: FAILED")
            all_passed = False
            if test_name == "Acceptance Criteria":
                criteria_failed.extend([
                    "Some acceptance criteria not met"
                ])
    
    # Generate JSON summary
    summary = {
        "tests_passed": all_passed,
        "test_output": f"Verification completed at {datetime.now().isoformat()}. "
                      f"File structure: {'OK' if file_structure_ok else 'FAILED'}. "
                      f"Test results: {len([r for _, r in test_results if r['success']])} passed, "
                      f"{len([r for _, r in test_results if not r['success']])} failed.",
        "criteria_met": criteria_met,
        "criteria_failed": criteria_failed
    }
    
    print(f"\n📋 FINAL RESULT: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
    
    if all_passed:
        print("\n🎉 The audit logging microservice implementation is COMPLETE and meets all acceptance criteria!")
        print("\nKey achievements:")
        print("• ✅ Cloud-native microservice architecture")
        print("• ✅ Kubernetes deployment configuration")
        print("• ✅ REST API endpoints for audit logging")
        print("• ✅ Structured JSON logging with correlation IDs")
        print("• ✅ Google Cloud Logging integration")
        print("• ✅ Compliance retention policies (7 years for transactions/security, 1 year for sessions)")
        print("• ✅ Data masking for sensitive information")
        print("• ✅ Immutable audit trail with integrity hashes")
        print("• ✅ Comprehensive test coverage")
    else:
        print("\n❌ Some issues need to be addressed before the implementation is complete.")
    
    print(f"\n📄 JSON Summary:")
    print(json.dumps(summary, indent=2))
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())