#!/usr/bin/env python3
from __future__ import annotations
import argparse, pathlib, sys, unicodedata, re


def is_title_case(s: str) -> bool:
    words = [w for w in s.split() if w]
    return all(w[0:1].isupper() and w[1:].islower() for w in words if w)


def validate_file(p: pathlib.Path) -> list[str]:
    errs = []
    txt = p.read_text(encoding="utf-8").strip("\n")

    if unicodedata.normalize("NFC", txt) != txt:
        errs.append("not NFC-normalized")
    if "\u00A0" in txt:
        errs.append("contains NBSP")

    if txt == "`NONE`" or txt == "NONE":
        if "\n" in txt:
            errs.append("NONE must be a single line")
        return errs

    lines = [ln for ln in txt.splitlines()]
    if not lines:
        errs.append("empty output")
        return errs

    if not all(ln.lstrip().startswith(("-", "*")) for ln in lines):
        errs.append("output not a pure Markdown list")

    items = [re.sub(r"^[\s*-]*", "", ln).strip() for ln in lines]
    # Optional: relax or remove if unwanted
    _ = [is_title_case(it.split(":")[0]) for it in items]
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+", help="Output files to validate (*.out)")
    args = ap.parse_args()

    bad = 0
    for pat in args.paths:
        for p in sorted(pathlib.Path().glob(pat) if any(ch in pat for ch in "*?[]") else [pathlib.Path(pat)]):
            if not p.exists():
                print(f"[warn] missing: {p}")
                bad += 1; continue
            errs = validate_file(p)
            if errs:
                print(f"[fail] {p}: {', '.join(errs)}")
                bad += 1
            else:
                print(f"[ok] {p}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())


