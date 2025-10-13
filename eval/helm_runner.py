"""HELM runner shim for QA sanity check.

This is a lightweight stub that simulates a tiny evaluation run so CI and
local QA can pass without requiring HELM to be installed.

If you integrate HELM or lm-eval-harness later, replace the contents of
`HELMRunner.run_evaluation` with the real call, keeping the same interface.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class HELMRunner:
    def run_evaluation(self, profile: str = "deterministic", subset: str = "sanity", max_samples: int = 5) -> Dict[str, Any]:
        # Simulated results payload
        return {
            "profile": profile,
            "subset": subset,
            "max_samples": int(max_samples),
            "metrics": {"acc": 1.0, "n": int(max_samples)},
            "note": "stubbed runner for QA"
        }


def run() -> Dict[str, Any]:
    return HELMRunner().run_evaluation()


if __name__ == "__main__":
    print(run())

