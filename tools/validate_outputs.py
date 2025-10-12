#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path


def is_ascii(s: str) -> bool:
    try:
        s.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False


def contains_nbsp(s: str) -> bool:
    return "\u00A0" in s


def is_single_line(s: str) -> bool:
    return "\n" not in s and "\r" not in s


def is_title_case(s: str) -> bool:
    # Simple heuristic: each word starts uppercase and contains only letters
    words = [w for w in s.split(" ") if w]
    if not words:
        return False
    for w in words:
        if not w[0].isalpha():
            return False
        if not w[0].isupper():
            return False
    return True


def validate_text(text: str, path: Path) -> bool:
    if not is_ascii(text):
        print(f"FAIL (non-ascii): {path}")
        return False
    if contains_nbsp(text):
        print(f"FAIL (nbsp): {path}")
        return False
    if not is_single_line(text):
        print(f"FAIL (multi-line): {path}")
        return False
    # Allow literal `UNKNOWN` to bypass Title Case check
    if text.strip() != "UNKNOWN" and not is_title_case(text.strip()):
        print(f"FAIL (not title case): {path} -> '{text}'")
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description="Validate output files for format policy")
    parser.add_argument("files", nargs="+", help="Output files to validate")
    args = parser.parse_args()

    ok = True
    for pattern in args.files:
        for p in Path().glob(pattern):
            try:
                text = p.read_text(encoding="utf-8").strip()
            except Exception as e:
                print(f"FAIL (read): {p} -> {e}")
                ok = False
                continue
            ok = validate_text(text, p) and ok

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()


