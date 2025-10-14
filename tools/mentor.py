#!/usr/bin/env python3
from __future__ import annotations
import argparse, pathlib, sys, time
from typing import List

sys.path.append(str(pathlib.Path(__file__).parent.parent))
from app.engine import PromptReviewEngine
from tools.domain_adapters import get_adapter

BANNER = "[mentor]"


def read_text(p: pathlib.Path) -> str:
    return p.read_text(encoding="utf-8")


def extract_questions(report_text: str) -> List[str]:
    qs: List[str] = []
    lines = report_text.splitlines()
    g0 = next((ln for ln in lines if ln.strip().startswith("- G0:")), "")
    g6 = next((ln for ln in lines if ln.strip().startswith("- G6:")), "")
    just = "\n".join(lines[-20:])
    if "G0: FAIL" in g0:
        qs.append("Will this task require REAL tool execution (browser/files/APIs), or should we SIMULATE? Choose one: [SIMULATE | TOOLS + list the tools].")
        qs.append("If tools are required, list selectors/endpoints or the tool policy (otherwise reply N/A).")
    if "G6: FAIL" in g6:
        qs.append("What is the strict OUTPUT CONTRACT? (e.g., JSON schema / one-line ASCII Title Case / `UNKNOWN` fallback).")
    if "unknown" in just.lower() or "fabricat" in just.lower():
        qs.append("List any facts that are UNKNOWN at prompt-time and confirm we should output `UNKNOWN` in those cases.")
    dedup: List[str] = []
    for q in qs:
        if q not in dedup:
            dedup.append(q)
    return dedup[:3]


def ask_user(qs: List[str]) -> str:
    print(f"{BANNER} Clarifications needed:")
    answers: List[str] = []
    for i, q in enumerate(qs, 1):
        print(f"Q{i}: {q}")
        try:
            a = input(f"A{i}: ").strip()
        except KeyboardInterrupt:
            print("\n[abort]")
            sys.exit(1)
        answers.append(f"Q{i}: {q}\nA{i}: {a}")
    return "\n".join(answers)


def merge_clarifications(prompt_text: str, clarifications_block: str) -> str:
    add = (
        "\n\n<CLARIFICATIONS>\n"
        "The following answers refine feasibility and output policy:\n"
        f"{clarifications_block}\n"
        "</CLARIFICATIONS>\n"
    )
    return prompt_text + add


def apply_domain_adapter(prompt_text: str, domain: str) -> str:
    adapter = get_adapter(domain)
    if not adapter:
        return prompt_text
    return prompt_text + "\n\n<DOMAIN_ADAPTER>\n" + adapter + "\n</DOMAIN_ADAPTER>\n"


def write_out(outdir: pathlib.Path, ts: str, name: str, text: str, fixed_names: bool) -> pathlib.Path:
    filename = name if fixed_names else f"{ts}_{name}"
    p = outdir / filename
    p.write_text(text, encoding="utf-8")
    print(f"{BANNER} wrote {p}")
    return p


def main() -> int:
    ap = argparse.ArgumentParser(description="Prompt Mentor — evaluate → clarify → rewrite → verify")
    ap.add_argument("prompt_file", help="Path to student's prompt (UTF-8 text)")
    ap.add_argument("--interactive", action="store_true", help="Ask clarifying questions if evaluator detects gaps")
    ap.add_argument("--domain", choices=["general","mapping","longctx","agentic"], default="general", help="Optional domain adapter")
    ap.add_argument("--outdir", default="outputs", help="Output directory")
    ap.add_argument("--fixed-names", action="store_true", help="Write report.txt/after.md/verification.txt instead of timestamped filenames")
    args = ap.parse_args()

    src = pathlib.Path(args.prompt_file).expanduser().resolve()
    if not src.exists():
        print(f"{BANNER} ERROR: file not found: {src}", file=sys.stderr)
        return 1
    student_prompt = read_text(src)
    outdir = pathlib.Path(args.outdir).resolve(); outdir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")

    eng = PromptReviewEngine()

    # 1) Evaluate (Gates 0–7)
    report = eng.evaluate(student_prompt)
    report_path = write_out(outdir, ts, "report.txt", report, args.fixed_names)

    # 2) Clarify (optional)
    clarifications = ""
    if args.interactive:
        qs = extract_questions(report)
        if qs:
            clarifications = ask_user(qs)
            student_prompt = merge_clarifications(student_prompt, clarifications)
            write_out(outdir, ts, "questions.txt", clarifications, args.fixed_names)

    # 3) Domain adapter (optional)
    student_prompt = apply_domain_adapter(student_prompt, args.domain)

    # 4) Rewrite (LLM-native perfected prompt)
    improved = eng.rewrite(student_prompt)
    improved_name = "after.md" if args.fixed_names else "perfected.md"
    improved_path = write_out(outdir, ts, improved_name, improved, args.fixed_names)

    # 5) Verify improved prompt (dry evaluation)
    verification = eng.evaluate(improved)
    verification_path = write_out(outdir, ts, "verification.txt", verification, args.fixed_names)

    # Guardrail banner on verification failures
    try:
        has_fail = any((ln.strip().startswith("- G") and "FAIL" in ln) for ln in verification.splitlines())
    except Exception:
        has_fail = False
    if has_fail:
        print(f"{BANNER} VERIFICATION FAIL — see {verification_path} (Gate Gx)")

    print(f"{BANNER} done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


