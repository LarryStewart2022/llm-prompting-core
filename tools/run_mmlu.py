#!/usr/bin/env python3
"""
MMLU integration sanity test.
"""
import argparse
import sys
from pathlib import Path

# Add eval module to path
sys.path.append(str(Path(__file__).parent.parent))

from eval.mmlu_runner import MMLURunner

def test_mmlu_sanity(profile="deterministic", subjects=5):
    """Run MMLU sanity test."""
    try:
        print(f"Running MMLU sanity test with profile: {profile}")
        
        runner = MMLURunner()
        
        # Run small subset for sanity check
        results = runner.run_evaluation(
            profile=profile,
            subjects=subjects,
            max_samples_per_subject=2  # Small number for sanity test
        )
        
        print(f"✓ MMLU sanity test passed")
        print(f"Results: {results}")
        return True
        
    except Exception as e:
        print(f"✗ MMLU sanity test failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Run MMLU sanity test")
    parser.add_argument("--profile", default="deterministic", help="Profile to use")
    parser.add_argument("--subjects", type=int, default=5, help="Number of subjects to test")
    
    args = parser.parse_args()
    
    if not test_mmlu_sanity(args.profile, args.subjects):
        sys.exit(1)

if __name__ == "__main__":
    main()
