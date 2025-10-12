#!/usr/bin/env python3
"""
Toggle exemplar conditions: 0-shot vs 1-shot (format) vs 2-shot (format+multi-word example),
run quick eval, and print mini table with deltas and CI.
"""
import argparse
import json
import math
import subprocess
from pathlib import Path


def run(cmd: list[str]):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True)


def load_summary(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def ci_of_delta(mean_a, sd_a, n_a, mean_b, sd_b, n_b):
    delta = mean_a - mean_b
    se_a = (sd_a / math.sqrt(n_a)) if n_a > 0 else float("inf")
    se_b = (sd_b / math.sqrt(n_b)) if n_b > 0 else float("inf")
    ci_lo = delta - 1.96 * math.sqrt(se_a**2 + se_b**2)
    ci_hi = delta + 1.96 * math.sqrt(se_a**2 + se_b**2)
    return delta, ci_lo, ci_hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["zero", "one", "two"], required=True)
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 43, 44, 45, 46])
    ap.add_argument("--out", default="results/module3")
    args = ap.parse_args()

    # Placeholder: hook into your ICL runner with different exemplar settings
    # Here we assume scripts/run_icl_ablation.py reads exemplars from skeleton or CLI.
    run([
        "python", "scripts/run_icl_ablation.py",
        "--profile", "deterministic",
        "--seeds", *list(map(str, args.seeds)),
        "--out", args.out,
        # You would pass switches like --exemplar_mode=zero/one/two
    ])

    summary_path = Path(args.out) / "icl_summary.json"
    data = load_summary(summary_path)

    # Expect rows for 0,1,2-shot in summary
    rows = { (r.get("nshot"), tuple(r.get("order", []))): r for r in data.get("summary", []) }
    zero = rows.get((0, ()))
    one = next((r for k, r in rows.items() if k[0] == 1), None)
    two = next((r for k, r in rows.items() if k[0] == 2), None)

    def fmt(row):
        if not row:
            return (None, None, None)
        return (row.get("mean_acc", 0.0), row.get("stdev_acc", 0.0), row.get("n_seeds", 0))

    m0, s0, n0 = fmt(zero)
    m1, s1, n1 = fmt(one)
    m2, s2, n2 = fmt(two)

    def safe_ci(ma, sa, na, mb, sb, nb):
        if None in (ma, sa, na, mb, sb, nb):
            return (None, None, None)
        return ci_of_delta(ma, sa, na, mb, sb, nb)

    d01, lo01, hi01 = safe_ci(m1, s1, n1, m0, s0, n0)
    d12, lo12, hi12 = safe_ci(m2, s2, n2, m1, s1, n1)

    def pass_str(delta, lo):
        if delta is None or lo is None:
            return "n/a"
        return "pass" if (delta >= 0.10 and lo > 0.0) else "fail"

    print("nshot\tΔpp\tci_lo\tci_hi\tpass")
    if d01 is not None:
        print(f"0→1\t{d01*100:.1f}\t{lo01*100:.1f}\t{hi01*100:.1f}\t{pass_str(d01, lo01)}")
    if d12 is not None:
        print(f"1→2\t{d12*100:.1f}\t{lo12*100:.1f}\t{hi12*100:.1f}\t{pass_str(d12, lo12)}")


if __name__ == "__main__":
    main()


