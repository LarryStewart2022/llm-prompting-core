# Capstone — <Track Name> — <Student ID>

## Objective
Describe the task (mapping / long-context / agentic). State the strict output contract and decoding pins.

Example (mapping):
> Map country names to their capital cities. Output exactly one line (ASCII-only, Title Case), or `UNKNOWN` if uncertain. Use deterministic decoding (t=0.0, seed=42..46).

## Prompts
- **Baseline**: `prompts/baseline.txt`
- **Optimized**: `prompts/optimized.txt` (constraints-first; edge-pin; NFC/no-NBSP; deterministic)

## Data
- **dev**: `data/dev.*` (NFC, no NBSP)
- **gold**: `data/gold.*` (mapping/long-context only)

## Results

### Seeds
42, 43, 44, 45, 46

### Decoding Profile
```yaml
temperature: 0.0
top_p: 1.0
stop: ["END_OF_INSTRUCTIONS"]
max_new_tokens: <appropriate>
```

### Summary
From `results/summary.json`:

- **delta_pp**: <Δ value> pp
- **ci_95**: { lo: <lower bound>, hi: <upper bound> }
- **n_seeds**: <number of seeds>

_(For agentic track, report pass_rate instead of delta_pp)_

### Per-Seed Results
- Baseline: `results/scored_baseline.json`
- Optimized: `results/scored_optimized.json`

| Seed | Baseline Acc | Optimized Acc |
|------|--------------|---------------|
| 42   | <acc>        | <acc>         |
| 43   | <acc>        | <acc>         |
| 44   | <acc>        | <acc>         |
| 45   | <acc>        | <acc>         |
| 46   | <acc>        | <acc>         |
| **Mean** | <mean>   | <mean>        |

## Decision (audit-friendly)

**Mapping example:**
> Adopt optimized prompt. Δ = +15.2 pp, CI95 = [10.5, 19.9], lower bound > 0. All Gates 0–7 PASS. The optimized prompt achieves the ≥10 pp threshold with statistical significance.

**Long-Context example:**
> Adopt front+edge-pin zero-shot prompt. Position sweep shows Δ = +25.0 pp (CI95 = [18.0, 32.0]), demonstrating that front+edge constraints outperform mid-prompt placement. All Gates 0–7 PASS.

**Agentic example:**
> Adopt optimized prompt. 100% schema-valid outputs across all 5 seeds. All Gates 0–7 PASS. The strict JSON schema contract and edge-pinned constraints ensure deterministic, parseable outputs.

## Mechanistic Justification

Explain **why** your optimized prompt works (5-8 bullets):

- **Edge-pin** → primacy/recency advantage; mid-prompt loses signal in long contexts
- **Token discipline** (NFC/no-NBSP) → prevents hidden drift and ensures exact literal matching
- **Deterministic decoding** → reproducibility across seeds; CI-tight variance
- **Format-first exemplar** (if used) → teaches policy without knowledge leakage (OR: zero-shot prevents exemplar confounds)
- **Strict output contract** → one-line/schema constraint reduces hallucination surface
- **Instruction/content separation** → clear `<CONTENT_OR_QUERY>` block prevents injection
- **Explicit stop token** → `END_OF_INSTRUCTIONS` ensures clean termination
- **Restatement at edge** → critical constraint repeated near generation point

## Gates 0-7 Compliance

- [x] **G0 Feasibility** — SIMULATION; deterministic decoding; no tool calls
- [x] **G1 Skeleton** — header → constraints → [exemplars] → content → edge-pin → stop
- [x] **G2 Decoding** — `<DECODING_SPEC>` block with t=0.0, seeds
- [x] **G3 Tokenization** — NFC/no-NBSP explicitly stated; exact literals used
- [x] **G4 Position** — edge-pin present; position sweep done (longctx)
- [x] **G5 ICL** — format-only or zero-shot (ablation justification provided)
- [x] **G6 Output Contract** — strict one-line/schema; `UNKNOWN` fallback
- [x] **G7 Safety** — `<CONTENT_OR_QUERY>` separation; no injection surface

## Reproduction

```bash
# From project root
make capstone-run TRACK=<your_track> STUDENT=<your_student_id>
make capstone-score TRACK=<your_track> STUDENT=<your_student_id>
make capstone-guard TRACK=<your_track> STUDENT=<your_student_id>
```

Expected output: `✅ [PASS] Capstone meets all acceptance criteria.`

## Notes

- All text files are NFC normalized with no NBSP
- Deterministic decoding ensures identical outputs across runs with the same seed
- Per-seed variance is CI-bounded; aggregate Δ meets acceptance threshold
- (Add any track-specific notes or observations)

---

**Version**: v1.1-skeleton  
**Date**: <YYYY-MM-DD>  
**Track**: <mapping|longctx|agentic>

