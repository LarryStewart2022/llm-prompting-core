import json, math, sys
from pathlib import Path

# Policy: allow exemplars ONLY if delta >= 0.10 (10 pp) AND 95% CI lower bound > 0.
# Reads results/module3/icl_summary.json. Exit code 0 = OK, 1 = violation.

SUMMARY_PATH = Path("results/module3/icl_summary.json")

def load_summary():
    if not SUMMARY_PATH.exists():
        print(f"Missing {SUMMARY_PATH}")
        sys.exit(1)
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def find_row(rows, nshot, order):
    for r in rows:
        if r.get("nshot") == nshot and r.get("order", []) == order:
            return r
    return None

if __name__ == "__main__":
    data = load_summary()
    rows = data.get("summary", [])
    best = data.get("best", {})

    # If best is zero-shot or missing, nothing to enforce.
    if not best or best.get("nshot") == 0:
        print("Policy OK: zero-shot or no best config.")
        sys.exit(0)

    zero = find_row(rows, nshot=0, order=[])
    if not zero:
        print("Missing zero-shot row in summary.")
        sys.exit(1)

    mean_best = float(best.get("mean_acc", 0.0))
    sd_best = float(best.get("stdev_acc", 0.0))
    n_best = int(best.get("n_seeds", 0) or 0)

    mean_zero = float(zero.get("mean_acc", 0.0))
    sd_zero = float(zero.get("stdev_acc", 0.0))
    n_zero = int(zero.get("n_seeds", 0) or 0)

    delta = mean_best - mean_zero
    # SE of delta assuming independence: sqrt( (sd_b^2/n_b) + (sd_z^2/n_z) )
    se_best = (sd_best / math.sqrt(n_best)) if n_best > 0 else float("inf")
    se_zero = (sd_zero / math.sqrt(n_zero)) if n_zero > 0 else float("inf")
    se_delta = math.sqrt(se_best**2 + se_zero**2)
    ci_low = delta - 1.96 * se_delta

    print(json.dumps({
        "best": best,
        "zero": zero,
        "delta": delta,
        "ci_low": ci_low,
    }, indent=2))

    threshold = 0.10
    if delta >= threshold and ci_low > 0.0:
        print("Policy OK: exemplars pass threshold.")
        sys.exit(0)
    else:
        print("Policy VIOLATION: exemplars do not pass threshold; keep zero-shot.")
        sys.exit(1)


