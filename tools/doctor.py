#!/usr/bin/env python3
from __future__ import annotations
import sys, pathlib, unicodedata


def check_stop():
    hits = []
    for p in pathlib.Path(".").rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in {".py", ".txt", ".yaml", ".yml"}:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if "END_OF_INSTRUCTIONS" in text:
            hits.append(str(p))
    return (len(hits) > 0, f"stop token present in {len(hits)} files")


def check_profiles():
    cfg = pathlib.Path("configs/decoding.yaml")
    if not cfg.exists():
        return (False, "configs/decoding.yaml missing")
    txt = cfg.read_text(encoding="utf-8")
    ok = all(k in txt for k in ["temperature: 0.0", "top_p: 1.0", "END_OF_INSTRUCTIONS"])
    return (ok, "deterministic profile looks pinned")


def check_nfc():
    bad = []
    data_dir = pathlib.Path("data")
    if not data_dir.exists():
        return (True, "data dir missing (skip)")
    for p in data_dir.rglob("*.*"):
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        if t != unicodedata.normalize("NFC", t) or "\u00a0" in t:
            bad.append(str(p))
    return (not bad, "data NFC/no-NBSP" if not bad else f"bad files: {bad[:3]}...")


def main():
    checks = [("stop", check_stop), ("profiles", check_profiles), ("data_nfc", check_nfc)]
    bad = 0
    for name, fn in checks:
        ok, msg = fn()
        print(("[OK] " if ok else "[FAIL] ") + name + " — " + msg)
        if not ok:
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())


