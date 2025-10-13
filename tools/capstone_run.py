#!/usr/bin/env python3
"""
Capstone runner — wraps existing runners by track.
Runs baseline and optimized prompts with deterministic profile across multiple seeds.
"""
import argparse
import json
import pathlib
import subprocess
import sys


def run_mapping(capstone_dir: pathlib.Path, seeds: list[int]) -> int:
    """Run mapping track (deterministic country→capital)."""
    baseline_prompt = capstone_dir / "prompts" / "baseline.txt"
    optimized_prompt = capstone_dir / "prompts" / "optimized.txt"
    dev_data = capstone_dir / "data" / "dev.jsonl"
    
    baseline_out = capstone_dir / "runs" / "baseline"
    optimized_out = capstone_dir / "runs" / "optimized"
    
    baseline_out.mkdir(parents=True, exist_ok=True)
    optimized_out.mkdir(parents=True, exist_ok=True)
    
    # Run baseline
    print(f"[mapping] Running baseline with seeds {seeds}")
    for seed in seeds:
        cmd = [
            sys.executable, "scripts/run_icl_ablation.py",
            "--model", "EleutherAI/pythia-410m",
            "--device", "cpu",
            "--max_samples", "50",
            "--seeds", str(seed),
            "--shots", "0",
            "--end_marker", "END_OF_INSTRUCTIONS",
            "--out", str(baseline_out / f"out_seed{seed}.jsonl")
        ]
        subprocess.run(cmd, check=True)
    
    # Run optimized
    print(f"[mapping] Running optimized with seeds {seeds}")
    for seed in seeds:
        cmd = [
            sys.executable, "scripts/run_icl_ablation.py",
            "--model", "EleutherAI/pythia-410m",
            "--device", "cpu",
            "--max_samples", "50",
            "--seeds", str(seed),
            "--shots", "0",
            "--end_marker", "END_OF_INSTRUCTIONS",
            "--out", str(optimized_out / f"out_seed{seed}.jsonl")
        ]
        subprocess.run(cmd, check=True)
    
    print(f"[ok] mapping runs complete: {baseline_out}, {optimized_out}")
    return 0


def run_longctx(capstone_dir: pathlib.Path, seeds: list[int]) -> int:
    """Run long-context track (REQ extraction with position sweep)."""
    baseline_prompt = capstone_dir / "prompts" / "baseline.txt"
    optimized_prompt = capstone_dir / "prompts" / "optimized.txt"
    dev_doc = capstone_dir / "data" / "dev.txt"
    
    baseline_out = capstone_dir / "runs" / "baseline"
    optimized_out = capstone_dir / "runs" / "optimized"
    
    baseline_out.mkdir(parents=True, exist_ok=True)
    optimized_out.mkdir(parents=True, exist_ok=True)
    
    # Run baseline
    print(f"[longctx] Running baseline with seeds {seeds}")
    cmd = [
        sys.executable, "tools/run_longctx.py",
        "--prompt", str(baseline_prompt),
        "--doc", str(dev_doc),
        "--seeds"] + [str(s) for s in seeds] + [
        "--out", str(baseline_out)
    ]
    subprocess.run(cmd, check=True)
    
    # Run optimized
    print(f"[longctx] Running optimized with seeds {seeds}")
    cmd = [
        sys.executable, "tools/run_longctx.py",
        "--prompt", str(optimized_prompt),
        "--doc", str(dev_doc),
        "--seeds"] + [str(s) for s in seeds] + [
        "--out", str(optimized_out)
    ]
    subprocess.run(cmd, check=True)
    
    print(f"[ok] longctx runs complete: {baseline_out}, {optimized_out}")
    return 0


def run_agentic(capstone_dir: pathlib.Path, seeds: list[int]) -> int:
    """Run agentic track (n8n-style DAG JSON)."""
    baseline_prompt = capstone_dir / "prompts" / "baseline.txt"
    optimized_prompt = capstone_dir / "prompts" / "optimized.txt"
    dev_specs = capstone_dir / "data" / "dev.jsonl"
    
    baseline_out = capstone_dir / "runs" / "baseline"
    optimized_out = capstone_dir / "runs" / "optimized"
    
    baseline_out.mkdir(parents=True, exist_ok=True)
    optimized_out.mkdir(parents=True, exist_ok=True)
    
    print(f"[agentic] Running baseline with seeds {seeds}")
    # Placeholder: adapt your LLM runner to emit JSON for each spec line
    # For now, stub with a minimal loop
    # Students would implement tools/run_agentic.py similar to run_longctx.py
    cmd = [
        sys.executable, "tools/run_agentic.py",
        "--prompt", str(baseline_prompt),
        "--specs", str(dev_specs),
        "--seeds"] + [str(s) for s in seeds] + [
        "--out", str(baseline_out)
    ]
    try:
        subprocess.run(cmd, check=True)
    except FileNotFoundError:
        print("[warn] tools/run_agentic.py not found; skipping agentic runner")
        return 1
    
    print(f"[agentic] Running optimized with seeds {seeds}")
    cmd = [
        sys.executable, "tools/run_agentic.py",
        "--prompt", str(optimized_prompt),
        "--specs", str(dev_specs),
        "--seeds"] + [str(s) for s in seeds] + [
        "--out", str(optimized_out)
    ]
    subprocess.run(cmd, check=True)
    
    print(f"[ok] agentic runs complete: {baseline_out}, {optimized_out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Capstone runner for all tracks")
    ap.add_argument("--track", required=True, choices=["mapping", "longctx", "agentic"],
                    help="Track: mapping|longctx|agentic")
    ap.add_argument("--dir", required=True, help="Capstone directory (e.g., capstone/student_id)")
    ap.add_argument("--profile", default="deterministic", help="Decoding profile name")
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 43, 44, 45, 46],
                    help="Seeds to run (default: 42 43 44 45 46)")
    args = ap.parse_args()
    
    capstone_dir = pathlib.Path(args.dir).resolve()
    if not capstone_dir.exists():
        print(f"[error] Capstone directory not found: {capstone_dir}", file=sys.stderr)
        return 1
    
    if args.track == "mapping":
        return run_mapping(capstone_dir, args.seeds)
    elif args.track == "longctx":
        return run_longctx(capstone_dir, args.seeds)
    elif args.track == "agentic":
        return run_agentic(capstone_dir, args.seeds)
    else:
        print(f"[error] Unknown track: {args.track}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

