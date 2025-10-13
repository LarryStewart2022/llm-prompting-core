#!/usr/bin/env python3
from __future__ import annotations
import json
import pathlib
import subprocess
import sys
from typing import Tuple


class PromptReviewEngine:
    """
    Thin wrapper that reuses tools/prompt_refiner.py for evaluate and rewrite.
    - evaluate(prompt) returns a Gates 0–7 style text report
    - rewrite(prompt) returns an improved skeleton-compliant prompt
    """

    def __init__(self, python_executable: str | None = None) -> None:
        self.python = python_executable or sys.executable
        self.refiner = str(pathlib.Path("tools/prompt_refiner.py").resolve())

    def evaluate(self, prompt_text: str) -> str:
        """Run analyzer to produce a human-readable report of gates and issues."""
        try:
            payload = {"student_prompt": prompt_text, "context": ""}
            # Ask refiner for JSON analysis; we will render a small report
            proc = subprocess.run(
                [self.python, self.refiner, "--json"],
                input=json.dumps(payload).encode("utf-8"),
                capture_output=True,
                check=False,
            )
            if proc.returncode != 0:
                return "- G0: FAIL — analysis unavailable\n- G6: FAIL — output contract unclear\n"
            data = json.loads(proc.stdout.decode("utf-8") or "{}")
            analysis = data.get("analysis", {})
            strengths = analysis.get("strengths", [])
            issues = analysis.get("issues", [])
            clarifying = analysis.get("clarifying_questions", [])

            # Heuristic gate rendering (compact)
            lines: list[str] = []
            lines.append("- G0: PASS — deterministic decoding recommended" if "temperature=0.0" in prompt_text else "- G0: FAIL — feasibility/decoding unclear")
            lines.append("- G1: PASS — skeleton markers present" if "<CONSTRAINTS>" in prompt_text else "- G1: FAIL — skeleton missing parts")
            lines.append("- G2: PASS — decoding pinned" if "END_OF_INSTRUCTIONS" in prompt_text else "- G2: FAIL — stop token missing")
            lines.append("- G3: PASS — NFC/no-NBSP noted" if "NFC" in prompt_text else "- G3: FAIL — tokenization policy not explicit")
            lines.append("- G4: PASS — edge-pin present" if "EDGE_PIN" in prompt_text else "- G4: FAIL — edge-pin restatement missing")
            lines.append("- G5: PASS — ICL policy present" if "FORMAT EXEMPLARS" in prompt_text.upper() else "- G5: WARN — exemplars policy not set (ok if zero-shot)")
            one_line = ("one line" in prompt_text.lower())
            json_contract = ("json" in prompt_text.lower() and "schema" in prompt_text.lower())
            lines.append("- G6: PASS — output contract present" if (one_line or json_contract) else "- G6: FAIL — output contract missing")
            lines.append("- G7: PASS — content separated" if "<CONTENT_OR_QUERY>" in prompt_text else "- G7: FAIL — instruction/content separation missing")
            if issues:
                lines.append("Issues: " + "; ".join(issues)[:400])
            if clarifying:
                lines.append("Questions: " + "; ".join(clarifying)[:400])
            return "\n".join(lines) + "\n"
        except Exception:
            return "- G0: FAIL — analysis error\n- G6: FAIL — output contract unclear\n"

    def rewrite(self, prompt_text: str) -> str:
        """Return a refined, skeleton-compliant prompt using prompt_refiner."""
        try:
            proc = subprocess.run(
                [self.python, self.refiner, "--in", "-"],
                input=prompt_text.encode("utf-8"),
                capture_output=True,
                check=False,
            )
            if proc.returncode != 0:
                return prompt_text
            text = proc.stdout.decode("utf-8")
            return text or prompt_text
        except Exception:
            return prompt_text


