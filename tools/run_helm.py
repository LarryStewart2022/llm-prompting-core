#!/usr/bin/env python3
"""
HELM integration sanity test.
"""
import argparse
import sys
from pathlib import Path

# Add eval module to path
sys.path.append(str(Path(__file__).parent.parent))

from eval.helm_runner import HELMRunner

def test_helm_sanity(profile="deterministic", subset="sanity"):
    """Run HELM sanity test."""
    try:
        print(f"Running HELM sanity test with profile: {profile}")
        
        runner = HELMRunner()
        
        # Run small subset for sanity check
        results = runner.run_evaluation(
            profile=profile,
            subset=subset,
            max_samples=5  # Small number for sanity test
        )
        
        print(f"✓ HELM sanity test passed")
        print(f"Results: {results}")
        return True
        
    except Exception as e:
        print(f"✗ HELM sanity test failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Run HELM sanity test")
    parser.add_argument("--profile", default="deterministic", help="Profile to use")
    parser.add_argument("--subset", default="sanity", help="Subset to test")
    
    args = parser.parse_args()
    
    if not test_helm_sanity(args.profile, args.subset):
        sys.exit(1)

if __name__ == "__main__":
    main()
