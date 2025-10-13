#!/usr/bin/env python3
"""
Capstone scorer — mapping/longctx use exact-match scoring; agentic uses schema validation.
"""
import argparse
import json
import math
import pathlib
import subprocess
import sys
import unicodedata

def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def _read_jsonl(p: pathlib.Path, key: str) -> list[str]:
    vals: list[str] = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            vals.append(_nfc(obj[key]).strip())
    return vals


def _read_outputs(out_path: pathlib.Path) -> list[str]:
    # one prediction per line, aligned to dev.jsonl
    lines = [_nfc(ln.rstrip("\n")) for ln in out_path.read_text(encoding="utf-8").splitlines()]
    return lines


def _score_exact(pred: list[str], gold: list[str]) -> float:
    if len(pred) != len(gold):
        # misalignment is a hard fail: score 0
        return 0.0
    correct = sum(1 for p, g in zip(pred, gold) if p == g)
    return correct / max(1, len(gold))


def score_mapping(student_dir: pathlib.Path, split: str = "optimized") -> dict:
    base = student_dir.resolve()
    dev = base / "data" / "dev.jsonl"
    gold = base / "data" / "gold.jsonl"
    runs = base / "runs" / split
    assert dev.exists() and gold.exists() and runs.exists(), "missing mapping files/runs"

    gold_y = _read_jsonl(gold, "output")
    results = []
    for out_file in sorted(runs.glob("out_seed*.out")):
        seed = int(out_file.stem.split("seed")[-1])
        pred = _read_outputs(out_file)
        acc = _score_exact(pred, gold_y)
        results.append({"seed": seed, "acc": acc, "path": str(out_file)})

    mean_acc = sum(r["acc"] for r in results) / max(1, len(results))
    return {"n": len(results), "per_seed": results, "mean_acc": mean_acc}


def score_longctx(capstone_dir: pathlib.Path) -> int:
    """Score long-context track using exact-match against gold."""
    gold = capstone_dir / "data" / "gold.txt"
    baseline_runs = capstone_dir / "runs" / "baseline"
    optimized_runs = capstone_dir / "runs" / "optimized"
    results_dir = capstone_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    
    # Reuse tools/score_longctx.py
    print("[longctx] Scoring baseline...")
    cmd = [
        sys.executable, "tools/score_longctx.py",
        "--dir", str(baseline_runs),
        "--gold", str(gold),
        "--out", str(results_dir / "scored_baseline.json")
    ]
    subprocess.run(cmd, check=True)
    
    print("[longctx] Scoring optimized...")
    cmd = [
        sys.executable, "tools/score_longctx.py",
        "--dir", str(optimized_runs),
        "--gold", str(gold),
        "--out", str(results_dir / "scored_optimized.json")
    ]
    subprocess.run(cmd, check=True)
    
    # Aggregate with tools/aggregate_longctx.py
    print("[longctx] Aggregating position sweep...")
    cmd = [
        sys.executable, "tools/aggregate_longctx.py",
        "--opt_scored", str(results_dir / "scored_optimized.json"),
        "--mid_scored", str(results_dir / "scored_baseline.json"),
        "--out", str(results_dir / "summary.json")
    ]
    subprocess.run(cmd, check=True)
    
    summary = json.loads((results_dir / "summary.json").read_text(encoding="utf-8"))
    print(f"[ok] longctx scored: Δ={summary['delta_pp']:.2f} pp, CI95=[{summary['ci_95']['lo']:.2f},{summary['ci_95']['hi']:.2f}]")
    return 0


def score_agentic(capstone_dir: pathlib.Path) -> int:
    """Score agentic track using schema validation (100% pass = accept)."""
    baseline_runs = capstone_dir / "runs" / "baseline"
    optimized_runs = capstone_dir / "runs" / "optimized"
    results_dir = capstone_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    
    # Placeholder: validate JSON schema for n8n DAG
    schema = {
        "type": "object",
        "required": ["nodes", "connections"],
        "properties": {
            "nodes": {"type": "array"},
            "connections": {"type": "array"}
        }
    }
    
    def validate_dir(run_dir: pathlib.Path) -> dict:
        scores = []
        for out_file in sorted(run_dir.glob("out_seed*.json")):
            seed = int(out_file.stem.replace("out_seed", ""))
            try:
                data = json.loads(out_file.read_text(encoding="utf-8"))
                # Basic schema check
                valid = isinstance(data.get("nodes"), list) and isinstance(data.get("connections"), list)
                scores.append({"seed": seed, "valid": valid, "path": str(out_file)})
            except Exception as e:
                scores.append({"seed": seed, "valid": False, "path": str(out_file), "error": str(e)})
        
        pass_rate = sum(1 for s in scores if s.get("valid", False)) / len(scores) if scores else 0.0
        return {"n": len(scores), "per_seed": scores, "pass_rate": pass_rate}
    
    print("[agentic] Validating baseline...")
    baseline_result = validate_dir(baseline_runs)
    (results_dir / "scored_baseline.json").write_text(json.dumps(baseline_result, indent=2), encoding="utf-8")
    
    print("[agentic] Validating optimized...")
    optimized_result = validate_dir(optimized_runs)
    (results_dir / "scored_optimized.json").write_text(json.dumps(optimized_result, indent=2), encoding="utf-8")
    
    summary = {
        "track": "agentic",
        "pass_rate_baseline": baseline_result["pass_rate"],
        "pass_rate_optimized": optimized_result["pass_rate"],
        "n_seeds": baseline_result["n"],
        "baseline": baseline_result,
        "optimized": optimized_result
    }
    (results_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    
    print(f"[ok] agentic scored: baseline={baseline_result['pass_rate']*100:.1f}%, optimized={optimized_result['pass_rate']*100:.1f}%")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Capstone scorer for all tracks")
    ap.add_argument("--track", required=True, choices=["mapping", "longctx", "agentic"],
                    help="Track: mapping|longctx|agentic")
    ap.add_argument("--dir", required=True, help="Capstone directory (e.g., capstone/student_id)")
    ap.add_argument("--split", default="optimized", choices=["baseline", "optimized"],
                    help="Run split to score (mapping only)")
    ap.add_argument("--out", help="Path to write scored JSON (mapping only)")
    args = ap.parse_args()
    
    capstone_dir = pathlib.Path(args.dir).resolve()
    if not capstone_dir.exists():
        print(f"[error] Capstone directory not found: {capstone_dir}", file=sys.stderr)
        return 1
    
    if args.track == "mapping":
        scored = score_mapping(capstone_dir, args.split)
        if not args.out:
            print("[error] --out is required for mapping scoring", file=sys.stderr)
            return 1
        out_path = pathlib.Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(scored, indent=2), encoding="utf-8")
        print(f"[ok] mapping/{args.split}: mean_acc={scored['mean_acc']:.3f}  seeds={scored['n']}")
        return 0
    elif args.track == "longctx":
        return score_longctx(capstone_dir)
    elif args.track == "agentic":
        return score_agentic(capstone_dir)
    else:
        print(f"[error] Unknown track: {args.track}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

