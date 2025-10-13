#!/usr/bin/env python3
"""
Prompt Refiner — analyze and improve a student's prompt using course best practices.

Default backend: local Ollama (no API key). If Ollama is unavailable, falls back
to a rule-based transformation using our constraints-first skeleton.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys
from typing import Any, Dict, Optional

# Local LLM client (Ollama)
try:
    from llm.ollama_client import generate as ollama_generate, DEFAULT_MODEL_NAME
except Exception:
    ollama_generate = None  # type: ignore
    DEFAULT_MODEL_NAME = "gpt-oss:latest"


CONSTRAINTS_CANON = (
    "- Normalize Unicode to NFC; prohibit NBSP (\u00A0)."
    "\n- Output must follow the contract precisely; no extra words or reasoning."
)

SKELETON_TEMPLATE = """
<HEADER>
You <briefly describe the task and role>.

<CONSTRAINTS>
{constraints}

<FORMAT EXEMPLARS>
# Optional: policy-only exemplar to teach format (not facts)
Input: <Example>
Output: `UNKNOWN`

<CONTENT_OR_QUERY>
<Input or content goes here>

<EDGE_PIN_RESTATEMENT>
<Restate the single most critical constraint exactly as enforced>

<STOP>
END_OF_INSTRUCTIONS

<DECODING_SPEC>
temperature=0.0; top_p=1.0; max_new_tokens=<appropriate>; seed=42; stop=["END_OF_INSTRUCTIONS"]
""".strip()


ANALYZE_PROMPT = """
You are an expert prompt engineer and auditor. Analyze the student's prompt for:
- Missing or weak constraints (NFC/no-NBSP, strict output contract, UNKNOWN fallback)
- Positional strategy (constraints up front, edge-pin restatement)
- Deterministic decoding pins and stop tokens
- Safety and instruction/content separation
- Format exemplars (policy-only, no knowledge leakage)

Return a compact JSON with fields: {
  "strengths": ["..."],
  "issues": ["..."],
  "clarifying_questions": ["..."],
  "recommended_constraints": ["..."],
  "notes": "..."
}
""".strip()

REFINE_PROMPT = """
You will rewrite the student's prompt into a constraints-first, edge-pinned skeleton.
Rules:
- Include strict output contract and `UNKNOWN` fallback if relevant
- Enforce NFC/no-NBSP
- Add <EDGE_PIN_RESTATEMENT> stating the single most critical constraint
- Add <DECODING_SPEC> with deterministic decoding and END_OF_INSTRUCTIONS stop
- If domain-specific details are unclear, keep placeholders but preserve structure

Output ONLY the improved prompt text, no commentary.
""".strip()


def read_text(path: Optional[str]) -> str:
    if not path:
        return sys.stdin.read()
    p = pathlib.Path(path)
    return p.read_text(encoding="utf-8")


def write_text(path: Optional[str], text: str) -> None:
    if not path:
        sys.stdout.write(text)
        sys.stdout.flush()
        return
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(text, encoding="utf-8")


def rule_based_refine(original: str, context: Optional[str]) -> str:
    # Heuristic: infer if prompt implies one-line or JSON contract, else keep generic
    lower = original.lower()
    contract_lines = []
    if "json" in lower or "schema" in lower:
        contract_lines.append("- Output strict JSON schema; no prose; invalid fields must be omitted or set to UNKNOWN.")
    else:
        contract_lines.append("- Output exactly one line; if uncertain, output `UNKNOWN`.")
    constraints = "\n".join([CONSTRAINTS_CANON] + contract_lines)
    return SKELETON_TEMPLATE.format(constraints=constraints)


def call_ollama(system: str, user: str, model: str, max_tokens: int = 512) -> str:
    if ollama_generate is None:
        raise RuntimeError("Ollama client not available")
    options = {"temperature": 0.0, "top_p": 1.0, "num_predict": max_tokens, "stop": ["END_OF_INSTRUCTIONS"]}
    # Single-string prompt (system + user concatenated)
    prompt = f"[SYSTEM]\n{system}\n[USER]\n{user}\n<STOP>\nEND_OF_INSTRUCTIONS"
    resp: Dict[str, Any] = ollama_generate(prompt=prompt, model=model or DEFAULT_MODEL_NAME, options=options, stream=False)
    return (resp.get("response") or "").strip()


def main() -> int:
    ap = argparse.ArgumentParser(description="Prompt Refiner — analyze and improve prompts using course best practices")
    ap.add_argument("--in", dest="in_path", help="Input prompt file (or omit to read stdin)")
    ap.add_argument("--out", dest="out_path", help="Output file for refined prompt (or omit to print to stdout)")
    ap.add_argument("--model", default=DEFAULT_MODEL_NAME, help="Ollama model (default from client)")
    ap.add_argument("--context", help="Optional extra context/answers to clarifying questions")
    ap.add_argument("--json", action="store_true", help="Emit JSON with analysis and refined prompt")
    args = ap.parse_args()

    original = read_text(args.in_path)
    context = read_text(args.context) if args.context else None

    analysis: Dict[str, Any] = {}
    refined: str = ""

    # Try LLM-assisted analysis + refinement first
    try:
        analyze_input = json.dumps({"student_prompt": original, "context": context or ""})
        analysis_text = call_ollama(
            system=ANALYZE_PROMPT,
            user=analyze_input,
            model=args.model,
            max_tokens=768,
        )
        try:
            analysis = json.loads(analysis_text)
        except Exception:
            analysis = {"notes": analysis_text}

        refine_input = json.dumps({
            "student_prompt": original,
            "context": context or "",
            "recommended_constraints": analysis.get("recommended_constraints", []),
        })
        refined = call_ollama(system=REFINE_PROMPT, user=refine_input, model=args.model, max_tokens=1024)
        # Guardrail: ensure minimal skeleton parts present; if not, fall back
        if "<CONSTRAINTS>" not in refined or "<EDGE_PIN" not in refined or "END_OF_INSTRUCTIONS" not in refined:
            raise RuntimeError("LLM refinement missing skeleton parts")
    except Exception:
        refined = rule_based_refine(original, context)
        if not analysis:
            analysis = {
                "notes": "LLM refinement unavailable; produced rule-based constraints-first skeleton.",
                "clarifying_questions": [
                    "What is the strict output contract (one line vs. JSON schema)?",
                    "Should UNKNOWN be used when uncertain?",
                    "What are the exact literals/stop tokens to enforce?",
                ],
            }

    if args.json:
        payload = {"analysis": analysis, "refined_prompt": refined}
        text = json.dumps(payload, indent=2)
        write_text(args.out_path, text)
    else:
        write_text(args.out_path, refined)
        # Print analysis to stderr for convenience
        sys.stderr.write("\n[analysis]\n" + json.dumps(analysis, indent=2) + "\n")
        sys.stderr.flush()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
