#!/usr/bin/env python3
from __future__ import annotations
import argparse, pathlib, json, re, unicodedata

LIST_PAT = re.compile(r'^\s*[-*]\s*(.+?)\s*$', re.M)


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def read_gold(p: pathlib.Path) -> list[str]:
    gold = [nfc(ln.strip()) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return gold


def parse_list_items(txt: str) -> list[str]:
    if txt.strip() in ("`NONE`", "NONE"):
        return []
    items = [nfc(m.group(1)) for m in LIST_PAT.finditer(txt)]
    return items


def exact_match(pred: list[str], gold: list[str]) -> float:
    return float(pred == gold)


def score_dir(outdir: pathlib.Path, gold: list[str]) -> dict:
    results = []
    for p in sorted(outdir.glob("out_seed*.out")):
        seed = int(p.stem.split("seed")[-1])
        pred = parse_list_items(p.read_text(encoding="utf-8"))
        acc = exact_match(pred, gold)
        results.append({"seed": seed, "acc": acc, "path": str(p)})
    return {"n": len(results), "per_seed": results, "mean_acc": sum(r["acc"] for r in results) / max(1, len(results))}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="Directory with out_seed*.out")
    ap.add_argument("--gold", required=True, help="Gold file with one title per line")
    ap.add_argument("--out", required=True, help="Path to write scored.json")
    args = ap.parse_args()

    outdir = pathlib.Path(args.dir).resolve()
    gold = read_gold(pathlib.Path(args.gold).resolve())
    scored = score_dir(outdir, gold)
    pathlib.Path(args.out).write_text(json.dumps(scored, indent=2), encoding="utf-8")
    print(f"[ok] scored {scored['n']} outputs in {outdir}  mean_acc={scored['mean_acc']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


