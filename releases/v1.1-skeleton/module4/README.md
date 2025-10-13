# Module 4 Release Bundle — Long-Context REQ Extraction

## Contents

- **Prompts:**
  - `optimized_zero_shot.txt` — Front+edge-pin prompt with verbatim "Req:" line selection
  - `mid_variant.txt` — Mid-prompt variant (constraints placed after document)

- **Data:**
  - `dev.txt` — Example long document with `[REQ_START]`/`[REQ_END]` markers
  - `gold.txt` — Gold standard requirement titles for exact-match scoring

- **Results:**
  - `opt_scored.json` — Per-seed accuracy for optimized prompt (mean=1.0)
  - `mid_scored.json` — Per-seed accuracy for mid-variant (mean=0.0)
  - `pos_sweep.json` — Aggregate position sweep (Δ=+100.0 pp, CI95=[100.0,100.0])

- **Configuration:**
  - `decoding.yaml` — Deterministic decoding profile (t=0.0, top_p=1.0, seed=42..46)

- **Report:**
  - `module4.md` — Full analysis, decision rationale, and teaching notes

## Summary

**Decision:** Adopt **front+edge-pin** zero-shot prompt for long-context REQ extraction.

- **Optimized prompt:** 1.00 mean accuracy (perfect across 5 seeds)
- **Mid-variant prompt:** 0.00 mean accuracy (fails completely)
- **Position sweep:** Δ=+100.0 pp, CI95=[100.0,100.0]

This demonstrates:
1. **Front+edge-pinning** of critical constraints ensures deterministic, verbatim compliance
2. **Explicit selection rules** ("select ONLY lines BEGIN with 'Req:'") prevent LLM drift/paraphrasing
3. **NFC/no-NBSP + exact literals** reduce variance and enable strict scoring
4. **Deterministic decoding** ensures consistent, testable behavior

## Reproduction

```bash
# From project root
make lab-longctx      # Run optimized prompt
make sweep-position   # Run mid-variant and aggregate
```

## Teaching Note

**Why it worked:**
- **Edge-pinning** places and **repeats** the critical rule at positions with highest attention utility
- **Exact selection rule** ("lines beginning with 'Req:'") prevents paraphrase or hallucination
- **Token discipline** (NFC, no-NBSP, exact literals) removes hidden variance sources
- **Deterministic decoding** ensures consistent, testable behavior

**Lesson:** Engineer prompts for the **model's mechanics**, not human prose: constraints up front, edge-pin, literal rules, deterministic decoding, then measure—keep only what wins.

## Version

- **Tag:** v1.1-skeleton
- **Date:** 2024-10-08
- **Seeds:** 42, 43, 44, 45, 46
- **Model:** Local Ollama (deterministic profile)

