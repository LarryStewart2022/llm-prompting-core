# Capstone — Prompt Engineering in Practice

## Overview

The capstone is where students synthesize Modules 0-4 into a **production-grade prompt package** with full evidence. This is not about clever wording—it's about building prompts the model can't misinterpret, then **proving** the gain with seeds, Δ, and CI.

## Tracks (choose one)

### 1. Deterministic Mapping (e.g., country → capital)
- **Goal**: Strict one-line output, `UNKNOWN` fallback, format-first exemplar optional
- **Acceptance**: Δ ≥ 10 pp vs baseline, CI95 lower bound > 0

### 2. Long-Context Extraction (focus-span REQ blocks)
- **Goal**: Verbatim extraction within spans; position sweep proves edge-pin
- **Acceptance**: Δ > 0 (front+edge-pin > mid), CI95 lower bound > 0

### 3. Agentic Spec Simulation (n8n-style DAG JSON)
- **Goal**: Strict JSON schema (`nodes`, `connections`), `UNKNOWN` for missing params; no prose
- **Acceptance**: 100% schema-valid outputs across all seeds

**All tracks require**: deterministic decoding, edge-pin, NFC/no-NBSP, strict output contracts.

---

## Acceptance Thresholds (pass/fail)

### Evidence
- **Mapping**: Δ ≥ 10 pp vs baseline, CI95 lower bound > 0
- **Long-Context**: Position sweep shows positive Δ (front+edge > mid), CI95 lower bound > 0
- **Agentic**: 100% schema-valid outputs across seeds

### Gates 0-7 (all must PASS)
- **G0 Feasibility** — SIMULATION vs tools; no fabrication
- **G1 Skeleton** — header → constraints → [exemplars] → content → edge-pin → stop
- **G2 Decoding** — profile pinned (t=0.0, top_p=1.0, stop, seed)
- **G3 Tokenization** — NFC/no-NBSP; exact literals
- **G4 Position** — edge-pin; position sweep for longctx
- **G5 ICL** — exemplars only if ablation-positive; format-only
- **G6 Output Contract** — strict schema or one-line; `UNKNOWN` fallback
- **G7 Safety** — instruction/content separation; no injection surface

---

## Submission Structure

```
capstone/<student_id>/
├─ prompts/
│  ├─ baseline.txt        # Original prompt (before optimization)
│  └─ optimized.txt       # Improved prompt (constraints-first, edge-pin, deterministic)
├─ data/
│  ├─ dev.*               # Task-specific inputs (NFC, no NBSP)
│  └─ gold.*              # Canonical answers (mapping/longctx only)
├─ runs/
│  ├─ baseline/           # Per-seed outputs from baseline
│  └─ optimized/          # Per-seed outputs from optimized
├─ results/
│  ├─ scored_baseline.json
│  ├─ scored_optimized.json
│  └─ summary.json        # delta_pp, ci_95, seeds, n
├─ reports/
│  └─ capstone.md         # Final report (see template in template/ directory)
└─ README.md              # Reproduction instructions
```

---

## Quick Start for Students

1. **Copy the template:**
   ```bash
   cp -r capstone/template capstone/<your_student_id>
   cd capstone/<your_student_id>
   ```

2. **Fill in your artifacts:**
   - `prompts/baseline.txt` — your starting prompt
   - `prompts/optimized.txt` — your improved prompt (use the skeleton structure)
   - `data/dev.*` and `data/gold.*` — your evaluation data

3. **Run experiments:**
   ```bash
   # From project root
   make capstone-run TRACK=<mapping|longctx|agentic> STUDENT=<your_student_id>
   make capstone-score TRACK=<your_track> STUDENT=<your_student_id>
   make capstone-guard TRACK=<your_track> STUDENT=<your_student_id>
   ```

4. **Write your report:**
   - Fill in `reports/capstone.md` (use the template provided)

5. **Submit when guard passes:**
   - `make capstone-guard` must print `✅ [PASS]`

---

## Tooling

### `tools/capstone_run.py`
Wraps existing runners by track. Runs baseline and optimized prompts with deterministic profile across multiple seeds.

### `tools/capstone_score.py`
- **Mapping/longctx**: Exact-match scoring against gold
- **Agentic**: Schema validation (100% pass = accept)

### `tools/capstone_guard.py`
Enforces per-track acceptance bar and gates 0-7. Prints `✅ [PASS]` or `❌ [FAIL]` with specific reasons.

---

## Grader Checklist

For instructors/TAs grading submissions:

1. **Run guard**: `make capstone-guard TRACK=<track> STUDENT=<student_id>`
   - Must print `✅ [PASS]`
2. **Check reproducibility**: Re-run with same seeds, verify identical outputs
3. **Review report**: Check mechanistic justification (5-8 bullets explaining why it works)
4. **Verify evidence**: Δ meets threshold, CI95 lower bound > 0 (or 100% pass for agentic)
5. **Audit gates**: All G0-G7 present in prompt and report

---

## Teaching Notes

### Why this works
- **Edge-pinning** → primacy/recency advantage; mid-prompt loses signal
- **Token discipline** (NFC/no-NBSP) → prevents hidden drift
- **Deterministic decoding** → reproducibility; CI-tight variance
- **Format-first exemplar** → teaches policy without knowledge leakage (OR: zero-shot prevents confounds)
- **Strict output contract** → reduces hallucination surface
- **Instruction/content separation** → prevents injection

### Student FAQ one-liner
> "The capstone isn't about clever wording. It's about building a prompt the model can't misinterpret: constraints first, edge-pinned, token-disciplined, deterministic—and then **proving** the gain (or the guarantee) with seeds, Δ, and CI. That's professional prompt engineering."

---

## Example: Long-Context Track (Module 4)

See `releases/v1.1-skeleton/module4/` for a complete, passing example:
- **Δ = +100.0 pp** (perfect front+edge-pin, failed mid-variant)
- **CI95 = [100.0, 100.0]**
- **All gates PASS**

---

## Version

- **Framework**: v1.1-skeleton
- **Date**: 2024-10-08
- **Seeds**: 42, 43, 44, 45, 46
- **Decoding**: deterministic (t=0.0, top_p=1.0, stop=["END_OF_INSTRUCTIONS"])

