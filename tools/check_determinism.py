#!/usr/bin/env python3
import argparse
import glob
import json
import sys


def main() -> int:
    ap = argparse.ArgumentParser(description="Check determinism across JSON outputs by comparing a specific key")
    ap.add_argument("--glob", required=True, help="Glob pattern for files, e.g., artifacts/deterministic/seed_*.json")
    ap.add_argument("--key", required=True, help="JSON key to compare (e.g., response)")
    args = ap.parse_args()

    paths = sorted(glob.glob(args.glob))
    if not paths:
        print(f"[error] No files matched: {args.glob}")
        return 1

    def load_key(path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            obj = json.load(f)
            return obj.get(args.key, "")

    first_val = load_key(paths[0])
    for p in paths[1:]:
        if load_key(p) != first_val:
            print(f"ERROR: Non-deterministic {args.key} detected in {p}")
            return 1

    print(f"✓ Determinism check passed - all {len(paths)} files have identical '{args.key}'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
