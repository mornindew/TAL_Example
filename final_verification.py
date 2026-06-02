#!/usr/bin/env python3
"""
Final comprehensive verification of all acceptance criteria.
"""

import re
from pathlib import Path

def verify_acceptance_criteria():
    """Verify all acceptance criteria are met."""
    
    report_path = Path("docs/phase1-completion-report.md")
    
    if not report_path.exists():
        return False, "Phase 1 completion report does not exist"
    
    with open(report_path, 'r') as f:
        content = f.read()
    
    results = []
    
    # Criterion 1: Phase 1 completion report created with all deliverables documented
    deliverables_check = [
        "TAL Source Code Migration",
        "NonStop Platform Implementation", 
        "PATHWAY Server Architecture",
        "TMF Transaction Management",
        "Enscribe Database Integration",
        "EMS Logging System",
        "Security Framework",
        "Build and Deployment Scripts"
    ]
    
    deliverables_found = all(deliverable in content for deliverable in deliverables_check)
    completion_status = "✅ COMPLETED" in content
    
    if deliverables_found and completion_status:
        results.append("✅ Phase 1 completion report created with all deliverables documented")
    else:
        results.append("❌ Phase 1 completion report missing deliverables or completion status")
    
    # Criterion 2: Phase 2 readiness assessment completed
    readiness_sections = [
        "Phase 2 Readiness Assessment",
        "Organizational Readiness",
        "Technical Foundation",
        "Cloud Enablement Readiness"
    ]
    
    readiness_found = all(section in content for section in readiness_sections)
    readiness_ratings = any(rating in content for rating in ["HIGH", "EXCELLENT", "MODERATE", "LOW"])
    
    if readiness_found and readiness_ratings:
        results.append("✅ Phase 2 readiness assessment completed")
    else:
        results.append("❌ Phase 2 readiness assessment incomplete")
    
    # Criterion 3: Risk assessment and mitigation strategies documented for next phase
    risk_sections = [
        "Risk Assessment",
        "Technical Risks",
        "Operational Risks", 
        "Timeline Risks",
        "Resource Risks",
        "Mitigation Strategies"
    ]
    
    risk_found = all(section in content for section in risk_sections)
    mitigation_found = "Mitigation Strategies" in content
    
    if risk_found and mitigation_found:
        results.append("✅ Risk assessment and mitigation strategies documented for next phase")
    else:
        results.append("❌ Risk assessment or mitigation strategies incomplete")
    
    # Additional quality checks
    word_count = len(content.split())
    if word_count > 5000:
        results.append(f"✅ Comprehensive documentation ({word_count} words)")
    else:
        results.append(f"❌ Documentation may be insufficient ({word_count} words)")
    
    # Check for recommendations
    if "Recommendations" in content and "Cloud Platform Selection" in content:
        results.append("✅ Recommendations for Phase 2 included")
    else:
        results.append("❌ Recommendations for Phase 2 missing")
    
    return results

if __name__ == "__main__":
    results = verify_acceptance_criteria()
    
    print("=== ACCEPTANCE CRITERIA VERIFICATION ===\n")
    
    for result in results:
        print(result)
    
    # Summary
    passed = sum(1 for r in results if r.startswith("✅"))
    total = len(results)
    
    print(f"\n=== SUMMARY ===")
    print(f"Criteria Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 ALL ACCEPTANCE CRITERIA MET!")
    else:
        print("⚠️  Some criteria need attention")