# Capstone Framework — Complete Deployment Summary

## ✅ What's Been Built

### 1. Core Tooling (3 CLI tools)

**`tools/capstone_run.py`** — Universal runner
- Wraps existing Module 3/4 runners by track
- Supports mapping (ICL ablation), longctx (REQ extraction), agentic (JSON schema)
- Runs baseline + optimized prompts with deterministic profile across 5 seeds

**`tools/capstone_score.py`** — Track-specific scoring
- **Mapping**: Exact-match accuracy vs gold (placeholder—needs integration with Module 3 scorer)
- **Longctx**: Reuses `tools/score_longctx.py` + `tools/aggregate_longctx.py`
- **Agentic**: Schema validation (nodes + connections present, 100% pass = accept)

**`tools/capstone_guard.py`** — Acceptance gate enforcer
- Checks Gates 0-7 programmatically (skeleton structure, NFC/no-NBSP, edge-pin, etc.)
- Validates track-specific thresholds:
  - Mapping: Δ ≥ 10 pp, CI95_lo > 0
  - Longctx: Δ > 0, CI95_lo > 0
  - Agentic: 100% schema-valid
- Prints `✅ [PASS]` or `❌ [FAIL]` with specific reasons

---

### 2. Template Submission Package

**`capstone/template/`** — Copy-ready student scaffold
- `prompts/baseline.txt`, `prompts/optimized.txt` (with skeleton structure)
- `data/README.md` (explains format per track)
- `reports/capstone.md` (complete report template with all required sections)
- `README.md` (quick start, acceptance thresholds, reproduction instructions)

---

### 3. Makefile Integration

**New targets:**
```makefile
capstone-run TRACK=<mapping|longctx|agentic> STUDENT=<student_id>
capstone-score TRACK=... STUDENT=...
capstone-guard TRACK=... STUDENT=...
capstone-all   # Run, score, guard in sequence
```

**Updated `make help`** — Lists all capstone targets with usage

---

### 4. Documentation

**`capstone/README.md`** — Instructor/TA guide
- Tracks overview with acceptance thresholds
- Grader checklist (how to verify submissions)
- Teaching notes (mechanistic justifications, student FAQ)
- Example reference (Module 4 as passing longctx submission)

**`CAPSTONE_SUMMARY.md`** (this file) — Deployment overview

---

## 🎯 Student Workflow (3 commands)

1. **Setup:**
   ```bash
   cp -r capstone/template capstone/<student_id>
   # Fill in prompts/, data/, reports/capstone.md
   ```

2. **Run & Score:**
   ```bash
   make capstone-all TRACK=<mapping|longctx|agentic> STUDENT=<student_id>
   ```

3. **Submit when guard passes:**
   ```bash
   make capstone-guard TRACK=<track> STUDENT=<student_id>
   # Must print: ✅ [PASS] Capstone meets all acceptance criteria.
   ```

---

## 📊 Acceptance Criteria (Gates + Evidence)

### Gates 0-7 (programmatic checks in `capstone_guard.py`)
- **G0 Feasibility** — Report mentions "simulation" or "deterministic"; no tool-calling
- **G1 Skeleton** — Prompt has `<HEADER>`, `<CONSTRAINTS>`, `<EDGE_PIN>`, `END_OF_INSTRUCTIONS`
- **G2 Decoding** — Prompt includes `temperature=0.0` or `<DECODING_SPEC>`
- **G3 Tokenization** — Prompt mentions "NFC" and "NBSP"
- **G4 Position** — Edge-pin present (verified in G1)
- **G5 ICL** — Prompt has "FORMAT EXEMPLARS" or report mentions "zero-shot"
- **G6 Output Contract** — Prompt specifies "one line" or "UNKNOWN" or "schema" or "JSON"
- **G7 Safety** — Prompt has `<CONTENT>` or `<CONTENT_OR_QUERY>` or `[DOCUMENT]`

### Evidence (track-specific)
- **Mapping**: Δ ≥ 10 pp, CI95 lower bound > 0
- **Longctx**: Δ > 0, CI95 lower bound > 0
- **Agentic**: 100% schema-valid outputs across all seeds

---

## 🔧 Instructor/TA Checklist

1. **Verify submission structure:**
   ```bash
   ls capstone/<student_id>/{prompts,data,runs,results,reports}
   ```

2. **Run guard:**
   ```bash
   make capstone-guard TRACK=<track> STUDENT=<student_id>
   ```
   - Must print `✅ [PASS]`

3. **Spot-check reproducibility:**
   ```bash
   make capstone-run TRACK=<track> STUDENT=<student_id>
   make capstone-score TRACK=<track> STUDENT=<student_id>
   # Compare with student's submitted results/summary.json
   ```

4. **Review report:**
   - Read `capstone/<student_id>/reports/capstone.md`
   - Check mechanistic justification (5-8 bullets)
   - Verify decision paragraph cites Δ/CI or pass_rate

5. **Audit prompts:**
   - Read `prompts/optimized.txt`
   - Confirm constraints-first structure
   - Verify edge-pin restatement near generation point

---

## 🧪 Example: Module 4 as Longctx Capstone

**Location:** `releases/v1.1-skeleton/module4/`

**Results:**
- **Δ = +100.0 pp** (optimized: 1.00, mid-variant: 0.00)
- **CI95 = [100.0, 100.0]**
- **All gates PASS**

**Key Techniques:**
- Verbatim "Req:" line extraction (explicit selection rule)
- Front+edge-pin (constraints at top + restatement near generation)
- NFC/no-NBSP + exact literals
- Deterministic decoding (t=0.0, seed=42..46)

**Teaching Value:**
- Shows 100% accuracy when constraints are explicit and positioned correctly
- Demonstrates complete failure (0%) when constraints are mid-prompt
- Proves edge-pin hypothesis with auditable Δ and CI

---

## 🚀 Next Steps

### For Students
1. Choose a track (mapping, longctx, or agentic)
2. Copy `capstone/template/` to `capstone/<your_id>/`
3. Build baseline and optimized prompts
4. Run experiments: `make capstone-all TRACK=... STUDENT=...`
5. Iterate until `make capstone-guard` passes
6. Submit `capstone/<your_id>/` directory

### For Instructors
1. Review this summary and `capstone/README.md`
2. Test the workflow with `capstone/template/` using Module 4 data
3. Adapt grading rubric to map Gates 0-7 to course learning objectives
4. (Optional) Add track-specific data scaffolds for students

### Optional Extensions
1. **Agentic runner** (`tools/run_agentic.py`) — Currently stubbed; needs implementation
2. **Mapping scorer integration** — Connect `capstone_score.py` to Module 3's exact-match logic
3. **CI integration** — Add GitHub Actions job to auto-grade submissions
4. **Streaming/windowed variant** — Module 4 extension with sink KV experiments

---

## 📚 Reference Materials

- **Prompt Skeleton**: `prompts/skeleton.txt` (format-first, edge-pin, NFC/no-NBSP)
- **Module 3 Report**: `reports/module3.md` (ICL policy, zero-shot decision)
- **Module 4 Report**: `reports/module4.md` (position sweep, verbatim extraction)
- **CHANGELOG**: Module 3 and 4 entries with Δ/CI summaries

---

## 🎓 Student FAQ One-Liner

> "The capstone isn't about clever wording. It's about building a prompt the model can't misinterpret: constraints first, edge-pinned, token-disciplined, deterministic—and then **proving** the gain (or the guarantee) with seeds, Δ, and CI. That's professional prompt engineering."

---

## Version

- **Framework**: v1.1-skeleton
- **Date**: 2024-10-08
- **Tools**: `capstone_run.py`, `capstone_score.py`, `capstone_guard.py`
- **Seeds**: 42, 43, 44, 45, 46
- **Decoding**: deterministic (t=0.0, top_p=1.0, stop=["END_OF_INSTRUCTIONS"])

