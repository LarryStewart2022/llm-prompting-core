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
import os
import unicodedata


def run_mapping(capstone_dir: pathlib.Path, seeds: list[int]) -> int:
    """Run mapping track. Emits one line per sample per seed in out_seed*.out."""
    from llm.ollama_client import generate as ollama_generate, DEFAULT_MODEL_NAME

    def _nfc(s: str) -> str:
        return unicodedata.normalize("NFC", s)

    def _read_jsonl_inputs(p: pathlib.Path) -> list[str]:
        vals: list[str] = []
        with p.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                vals.append(_nfc(obj.get("input", "").strip()))
        return vals

    def _inject(template: str, inp: str) -> str:
        if "{{INPUT}}" in template:
            return template.replace("{{INPUT}}", inp)
        return template + "\nInput: " + inp

    baseline_prompt = capstone_dir / "prompts" / "baseline.txt"
    optimized_prompt = capstone_dir / "prompts" / "optimized.txt"
    dev_data = capstone_dir / "data" / "dev.jsonl"

    baseline_out = capstone_dir / "runs" / "baseline"
    optimized_out = capstone_dir / "runs" / "optimized"

    baseline_out.mkdir(parents=True, exist_ok=True)
    optimized_out.mkdir(parents=True, exist_ok=True)

    inputs = _read_jsonl_inputs(dev_data)
    baseline_t = _nfc(baseline_prompt.read_text(encoding="utf-8"))
    optimized_t = _nfc(optimized_prompt.read_text(encoding="utf-8"))

    temperature, top_p, stop, max_tokens = 0.0, 1.0, ["END_OF_INSTRUCTIONS"], 64

    def _call_ollama(model: str, prompt: str, seed: int) -> str:
        options = {
            "temperature": temperature,
            "top_p": top_p,
            "seed": seed,
            "num_predict": max_tokens,
            "stop": stop,
        }
        resp = ollama_generate(prompt=prompt, model=model or DEFAULT_MODEL_NAME, options=options, stream=False)
        return (resp.get("response") or "").strip()

    model = os.environ.get("OLLAMA_MODEL", DEFAULT_MODEL_NAME)

    print(f"[mapping] Running baseline with seeds {seeds}")
    for seed in seeds:
        out_path = baseline_out / f"out_seed{seed}.out"
        with out_path.open("w", encoding="utf-8", newline="\n") as wf:
            for inp in inputs:
                prompt = _inject(baseline_t, inp)
                txt = _call_ollama(model, prompt, seed)
                wf.write(txt.replace("\n", " ").strip() + "\n")

    print(f"[mapping] Running optimized with seeds {seeds}")
    for seed in seeds:
        out_path = optimized_out / f"out_seed{seed}.out"
        with out_path.open("w", encoding="utf-8", newline="\n") as wf:
            for inp in inputs:
                prompt = _inject(optimized_t, inp)
                txt = _call_ollama(model, prompt, seed)
                wf.write(txt.replace("\n", " ").strip() + "\n")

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
    """Run agentic track (strict JSON with nodes/connections)."""
    baseline_prompt = capstone_dir / "prompts" / "baseline.txt"
    optimized_prompt = capstone_dir / "prompts" / "optimized.txt"
    scenario = capstone_dir / "data" / "dev.txt"

    baseline_out = capstone_dir / "runs" / "baseline"
    optimized_out = capstone_dir / "runs" / "optimized"

    baseline_out.mkdir(parents=True, exist_ok=True)
    optimized_out.mkdir(parents=True, exist_ok=True)

    print(f"[agentic] Running baseline with seeds {seeds}")
    cmd = [
        sys.executable, "tools/run_agentic.py",
        "--prompt", str(baseline_prompt),
        "--scenario", str(scenario),
        "--seeds"] + [str(s) for s in seeds] + [
        "--out", str(baseline_out)
    ]
    subprocess.run(cmd, check=True)

    print(f"[agentic] Running optimized with seeds {seeds}")
    cmd = [
        sys.executable, "tools/run_agentic.py",
        "--prompt", str(optimized_prompt),
        "--scenario", str(scenario),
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

