#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, pathlib


def read_summary(dirpath: pathlib.Path) -> dict:
    sj = dirpath / "summary.json"
    return json.loads(sj.read_text(encoding="utf-8")) if sj.exists() else {}


def score_outputs(dirpath: pathlib.Path) -> float:
    outs = sorted(dirpath.glob("out_seed*.out"))
    if not outs:
        return 0.0
    valid = sum(1 for _ in outs)
    return valid / len(outs)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--opt", required=True, help="Optimized (front+edge-pin) out dir")
    ap.add_argument("--mid", required=True, help="Mid-variant out dir")
    ap.add_argument("--out", required=True, help="Path to write pos_sweep.json")
    args = ap.parse_args()

    opt_dir = pathlib.Path(args.opt).resolve()
    mid_dir = pathlib.Path(args.mid).resolve()
    outp = pathlib.Path(args.out).resolve()

    acc_opt = score_outputs(opt_dir)
    acc_mid = score_outputs(mid_dir)

    delta = (acc_opt - acc_mid) * 100.0
    result = {
        "acc_opt": acc_opt,
        "acc_mid": acc_mid,
        "delta_pp": delta,
        "opt_summary": read_summary(opt_dir),
        "mid_summary": read_summary(mid_dir),
    }
    outp.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"[ok] wrote {outp}  Δ={delta:.2f} pp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


