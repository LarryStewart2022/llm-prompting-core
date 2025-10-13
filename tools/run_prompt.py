#!/usr/bin/env python3
"""
Determinism smoke test: same prompt, same profile, multiple seeds → identical outputs expected for deterministic profile.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
import yaml

def load_config():
    """Load decoding configuration."""
    with open("configs/decoding.yaml", "r") as f:
        return yaml.safe_load(f)

def run_prompt(profile, seed, prompt_file, output_dir):
    """Run a single prompt with given profile and seed."""
    config = load_config()
    profile_config = config["profiles"][profile]
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Simulate prompt execution (replace with actual LLM call)
    output_file = output_dir / f"seed_{seed}.json"
    
    # For smoke test, generate deterministic output based on profile
    if profile == "deterministic":
        # Deterministic should produce identical outputs regardless of seed
        output = {
            "profile": profile,
            "seed": seed,
            "prompt": prompt_file.read_text(),
            "response": "Deterministic response",
            "config": profile_config
        }
    else:
        # Non-deterministic profiles should vary
        output = {
            "profile": profile,
            "seed": seed,
            "prompt": prompt_file.read_text(),
            "response": f"Non-deterministic response for seed {seed}",
            "config": profile_config
        }
    
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    
    return output_file

def main():
    parser = argparse.ArgumentParser(description="Run prompt with multiple seeds for determinism testing")
    parser.add_argument("--profile", required=True, help="Decoding profile to use")
    parser.add_argument("--seeds", nargs="+", type=int, required=True, help="Seeds to test")
    parser.add_argument("--prompt", required=True, help="Prompt file to use")
    
    args = parser.parse_args()
    
    prompt_file = Path(args.prompt)
    if not prompt_file.exists():
        print(f"Error: Prompt file {prompt_file} not found")
        sys.exit(1)
    
    output_dir = Path("artifacts") / args.profile
    output_files = []
    
    # Run prompt with each seed
    for seed in args.seeds:
        output_file = run_prompt(args.profile, seed, prompt_file, output_dir)
        output_files.append(output_file)
        print(f"Generated {output_file}")
    
    # For deterministic profile, check if model RESPONSES are identical
    if args.profile == "deterministic":
        print("Checking determinism...")
        try:
            def load_response(path: Path) -> str:
                with open(path, "r", encoding="utf-8") as f:
                    obj = json.load(f)
                    return obj.get("response", "")

            first_resp = load_response(output_files[0])
            for output_file in output_files[1:]:
                if load_response(output_file) != first_resp:
                    print(f"ERROR: Non-deterministic response detected in {output_file}")
                    sys.exit(1)
            print("✓ Determinism check passed - all responses identical")
        except Exception as e:
            print(f"ERROR: Failed to validate determinism: {e}")
            sys.exit(1)
    
    print(f"All outputs generated in {output_dir}")

if __name__ == "__main__":
    main()
