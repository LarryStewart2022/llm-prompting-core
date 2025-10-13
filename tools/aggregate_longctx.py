#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, pathlib, math


def load_scored(p: pathlib.Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def mean_and_se(per_seed: list[dict]) -> tuple[float, float, int]:
    accs = [r["acc"] for r in per_seed]
    n = len(accs)
    m = sum(accs) / max(1, n)
    if n <= 1:
        return (m, float("nan"), n)
    var = sum((a - m) ** 2 for a in accs) / (n - 1)
    se = math.sqrt(var / n)
    return (m, se, n)


def ci95(mean_pp: float, se_pp: float, n: int) -> tuple[float, float]:
    t = 2.776 if n <= 30 else 1.96
    hw = t * se_pp
    return (mean_pp - hw, mean_pp + hw)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--opt_scored", required=True, help="results/module4/opt/scored.json")
    ap.add_argument("--mid_scored", required=True, help="results/module4/mid/scored.json")
    ap.add_argument("--out", required=True, help="results/module4/pos_sweep.json")
    args = ap.parse_args()

    opt = load_scored(pathlib.Path(args.opt_scored).resolve())
    mid = load_scored(pathlib.Path(args.mid_scored).resolve())

    m_opt, se_opt, n_opt = mean_and_se(opt["per_seed"])
    m_mid, se_mid, n_mid = mean_and_se(mid["per_seed"])

    delta = (m_opt - m_mid) * 100.0
    se_delta = math.sqrt((se_opt ** 2 if not math.isnan(se_opt) else 0) + (se_mid ** 2 if not math.isnan(se_mid) else 0)) * 100.0
    lo, hi = ci95(delta, se_delta, min(n_opt, n_mid))

    out = {
        "acc_opt": m_opt, "acc_mid": m_mid,
        "delta_pp": delta, "ci_95": {"lo": lo, "hi": hi},
        "n_seeds_opt": n_opt, "n_seeds_mid": n_mid,
        "opt": opt, "mid": mid,
    }
    pathlib.Path(args.out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[ok] Δ={delta:.2f} pp  CI95=[{lo:.2f},{hi:.2f}]  seeds={n_opt}/{n_mid}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


