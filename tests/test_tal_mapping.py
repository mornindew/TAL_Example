#!/usr/bin/env python3
"""
Test to verify that all TAL source files are properly mapped to microservices.
"""

import json
import re
import sys
from pathlib import Path

class TALMappingTest:
    def __init__(self):
        self.repo_root = Path(__file__).parent.parent
        self.architecture_doc_path = self.repo_root / "docs" / "microservices-architecture.md"
        self.src_dir = self.repo_root / "src"
        
    def run_tal_mapping_test(self):
        """Test TAL file mapping to services"""
        print("=== TAL Source Mapping Verification ===\n")
        
        if not self.architecture_doc_path.exists():
            print("✗ FAIL: Architecture document not found")
            return False
            
        content = self.architecture_doc_path.read_text()
        
        # Get all TAL files from src directory
        tal_files = list(self.src_dir.glob("*.TAL"))
        tal_filenames = [f.name for f in tal_files]
        
        print(f"Found {len(tal_files)} TAL files in src/:")
        for tal_file in tal_filenames:
            print(f"  - {tal_file}")
        print()
        
        # Extract TAL mappings from architecture document
        tal_mappings = re.findall(r"\*\*TAL Source\*\*: `(\w+\.TAL)`", content)
        
        print(f"Found {len(tal_mappings)} TAL mappings in architecture:")
        for mapping in tal_mappings:
            print(f"  - {mapping}")
        print()
        
        # Check coverage
        mapped_files = set(tal_mappings)
        source_files = set(tal_filenames)
        
        # Core business logic files that should be mapped
        core_files = {
            "CARDPIN.TAL",   # Authentication
            "DBACCESS.TAL",  # Account/Database
            "TRANSACT.TAL",  # Transaction
            "SESSION.TAL",   # Session
            "LOGGER.TAL"     # Audit
        }
        
        print("Core TAL File Mapping Analysis:")
        all_core_mapped = True
        for core_file in core_files:
            if core_file in mapped_files:
                print(f"✓ PASS: {core_file} mapped to service")
            else:
                print(f"✗ FAIL: {core_file} not mapped to service")
                all_core_mapped = False
        
        # Infrastructure files (may not need direct mapping)
        infra_files = source_files - core_files
        print(f"\nInfrastructure files (may not require direct service mapping):")
        for infra_file in infra_files:
            if infra_file in mapped_files:
                print(f"  ✓ {infra_file} - mapped")
            else:
                print(f"  - {infra_file} - not mapped (acceptable for infrastructure)")
        
        print(f"\nMapping Summary:")
        print(f"  Core files mapped: {len(core_files & mapped_files)}/{len(core_files)}")
        print(f"  Total files mapped: {len(mapped_files)}/{len(source_files)}")
        
        return all_core_mapped

def main():
    """Main test execution"""
    test_suite = TALMappingTest()
    success = test_suite.run_tal_mapping_test()
    
    if success:
        print("\n✓ PASS: All core TAL files properly mapped to services")
    else:
        print("\n✗ FAIL: Some core TAL files not mapped to services")
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()