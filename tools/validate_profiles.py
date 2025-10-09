#!/usr/bin/env python3
"""
Profile validation: ensure profiles are distinct and properly configured.
"""
import json
import yaml
from pathlib import Path

def load_config():
    """Load decoding configuration."""
    with open("configs/decoding.yaml", "r") as f:
        return yaml.safe_load(f)

def validate_profiles():
    """Validate that profiles are distinct and properly configured."""
    config = load_config()
    profiles = config["profiles"]
    
    print("Profile configurations:")
    print(json.dumps(profiles, indent=2))
    
    # Check deterministic profile
    det = profiles.get("deterministic", {})
    if det.get("do_sample", True) != False:
        print("ERROR: Deterministic profile should have do_sample=false")
        return False
    if det.get("temperature", 1.0) != 0.0:
        print("ERROR: Deterministic profile should have temperature=0.0")
        return False
    
    # Check default profile
    default = profiles.get("default", {})
    if not (0.1 <= default.get("temperature", 0) <= 0.5):
        print("WARNING: Default profile temperature should be ~0.2-0.5")
    
    # Check creative profile
    creative = profiles.get("creative", {})
    if creative.get("temperature", 0) < 0.6:
        print("WARNING: Creative profile temperature should be ~0.7+")
    if creative.get("top_p", 1.0) > 0.98:
        print("WARNING: Creative profile top_p should be ~0.95")
    
    print("✓ Profile validation passed")
    return True

if __name__ == "__main__":
    if not validate_profiles():
        exit(1)
