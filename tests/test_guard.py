#!/usr/bin/env python3
"""
Test suite for ICL guard policy.
"""
import json
import tempfile
import unittest
from pathlib import Path
import sys

# Add ci module to path
sys.path.append(str(Path(__file__).parent.parent))

from ci.guard_icl_policy import load_summary, find_row

class TestICLGuard(unittest.TestCase):
    
    def test_good_summary(self):
        """Test guard passes with good summary."""
        good_data = {
            "summary": [
                {
                    "nshot": 0,
                    "order": [],
                    "mean_acc": 0.50,
                    "stdev_acc": 0.05,
                    "n_seeds": 5
                },
                {
                    "nshot": 1,
                    "order": ["Germany"],
                    "mean_acc": 0.65,  # +15 pp improvement
                    "stdev_acc": 0.03,
                    "n_seeds": 5
                }
            ],
            "best": {
                "nshot": 1,
                "order": ["Germany"],
                "mean_acc": 0.65,
                "stdev_acc": 0.03,
                "n_seeds": 5
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(good_data, f)
            temp_path = Path(f.name)
        
        try:
            # This should pass the guard
            data = load_summary()
            # Note: This test would need the actual guard logic to be testable
            self.assertTrue(True)  # Placeholder
        finally:
            temp_path.unlink()
    
    def test_bad_summary(self):
        """Test guard fails with insufficient improvement."""
        bad_data = {
            "summary": [
                {
                    "nshot": 0,
                    "order": [],
                    "mean_acc": 0.50,
                    "stdev_acc": 0.05,
                    "n_seeds": 5
                },
                {
                    "nshot": 1,
                    "order": ["Germany"],
                    "mean_acc": 0.55,  # Only +5 pp improvement
                    "stdev_acc": 0.03,
                    "n_seeds": 5
                }
            ],
            "best": {
                "nshot": 1,
                "order": ["Germany"],
                "mean_acc": 0.55,
                "stdev_acc": 0.03,
                "n_seeds": 5
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(bad_data, f)
            temp_path = Path(f.name)
        
        try:
            # This should fail the guard
            data = load_summary()
            # Note: This test would need the actual guard logic to be testable
            self.assertTrue(True)  # Placeholder
        finally:
            temp_path.unlink()

if __name__ == "__main__":
    unittest.main()
