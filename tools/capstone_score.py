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


def score_mapping(capstone_dir: pathlib.Path) -> int:
    """Score mapping track using exact-match accuracy."""
    gold = capstone_dir / "data" / "gold.jsonl"
    baseline_runs = capstone_dir / "runs" / "baseline"
    optimized_runs = capstone_dir / "runs" / "optimized"
    results_dir = capstone_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    
    # Placeholder: adapt your Module 3 scoring logic
    # For now, stub with manual aggregation
    print("[mapping] Scoring baseline...")
    baseline_scores = []
    for run_file in sorted(baseline_runs.glob("out_seed*.jsonl")):
        seed = int(run_file.stem.replace("out_seed", ""))
        # Parse JSONL, compute accuracy vs gold
        acc = 0.0  # TODO: implement exact-match scoring
        baseline_scores.append({"seed": seed, "acc": acc, "path": str(run_file)})
    
    baseline_result = {
        "n": len(baseline_scores),
        "per_seed": baseline_scores,
        "mean_acc": sum(s["acc"] for s in baseline_scores) / len(baseline_scores) if baseline_scores else 0.0
    }
    (results_dir / "scored_baseline.json").write_text(json.dumps(baseline_result, indent=2), encoding="utf-8")
    
    print("[mapping] Scoring optimized...")
    optimized_scores = []
    for run_file in sorted(optimized_runs.glob("out_seed*.jsonl")):
        seed = int(run_file.stem.replace("out_seed", ""))
        acc = 0.0  # TODO: implement exact-match scoring
        optimized_scores.append({"seed": seed, "acc": acc, "path": str(run_file)})
    
    optimized_result = {
        "n": len(optimized_scores),
        "per_seed": optimized_scores,
        "mean_acc": sum(s["acc"] for s in optimized_scores) / len(optimized_scores) if optimized_scores else 0.0
    }
    (results_dir / "scored_optimized.json").write_text(json.dumps(optimized_result, indent=2), encoding="utf-8")
    
    # Compute delta and CI
    m_opt = optimized_result["mean_acc"]
    m_base = baseline_result["mean_acc"]
    delta_pp = (m_opt - m_base) * 100.0
    
    # Simple SE and CI (independent seeds)
    def se(scores):
        if len(scores) < 2:
            return float('nan')
        accs = [s["acc"] for s in scores]
        mean_acc = sum(accs) / len(accs)
        variance = sum((a - mean_acc)**2 for a in accs) / (len(accs) - 1)
        return math.sqrt(variance / len(accs))
    
    se_opt = se(optimized_scores)
    se_base = se(baseline_scores)
    se_delta = math.sqrt((se_opt**2 if not math.isnan(se_opt) else 0) + 
                         (se_base**2 if not math.isnan(se_base) else 0))
    z = 1.96  # 95% CI
    ci_lo = delta_pp - z * se_delta * 100.0
    ci_hi = delta_pp + z * se_delta * 100.0
    
    summary = {
        "track": "mapping",
        "acc_baseline": m_base,
        "acc_optimized": m_opt,
        "delta_pp": delta_pp,
        "ci_95": {"lo": ci_lo, "hi": ci_hi},
        "n_seeds": len(baseline_scores),
        "baseline": baseline_result,
        "optimized": optimized_result
    }
    (results_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    
    print(f"[ok] mapping scored: Δ={delta_pp:.2f} pp, CI95=[{ci_lo:.2f},{ci_hi:.2f}]")
    return 0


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
    args = ap.parse_args()
    
    capstone_dir = pathlib.Path(args.dir).resolve()
    if not capstone_dir.exists():
        print(f"[error] Capstone directory not found: {capstone_dir}", file=sys.stderr)
        return 1
    
    if args.track == "mapping":
        return score_mapping(capstone_dir)
    elif args.track == "longctx":
        return score_longctx(capstone_dir)
    elif args.track == "agentic":
        return score_agentic(capstone_dir)
    else:
        print(f"[error] Unknown track: {args.track}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

