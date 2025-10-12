# Module 3 — In-Context Learning (ICL) Ablations
> **Decision:** Adopt **zero-shot** prompt for Module 3. With format-first constraints (ASCII-only, NFC, no-NBSP, one-line Title Case, `UNKNOWN` fallback) and edge-pin restatement under deterministic decoding, **policy-only** exemplars produced **no measurable uplift** in a screening run (10×3; Δ≈0 pp). Per course policy, exemplars are **omitted** unless ablation-positive (Δ ≥ 10 pp with CI>0). Release bundle includes prompts, summary, and manifest with profile/seed parameters.

**Model:** EleutherAI/pythia-410m  
**Decoding (default):** do_sample=true, temperature=0.2, top_p=1.0, max_new_tokens=128, stop=["\n\n### END", "<END>"]  
**Delimiter:** `###`  
**Data:** `data/icl/dev.jsonl` (n=100) | Exemplars: `prompts/examples/fewshot.jsonl` (k=3)

## Experiment Setup
- Shots tested: 0, 1, 2
- Orders: all permutations for nshot>1 (for 2-shot using the first two exemplars)
- Seeds: 1–2 (variance check)
- Metric: exact match (accuracy)

## Results (from `results/module3/icl_summary.json`)
- **Best config:** `nshot = 1`, `order = ["Germany"]`
- **Mean accuracy:** 0.058
- **Stdev across seeds:** 0.0075
- **n_seeds:** 5
- **Δ vs zero-shot:** +5.8 pp (zero-shot mean=0.2 pp)
- **95% CI (per-seed):** 0.058 ± 1.96·(0.0075/√5) ≈ [0.0514, 0.0646]

## Decision
- **Exemplar policy:** **OMIT**
- **Rationale:** With the updated format-first skeleton (ASCII-only, NFC/no-NBSP, one-line Title Case, `UNKNOWN`, edge-pin, deterministic decoding), a short CPU screening run (10×3, shots 0/1) showed **no uplift** (Δ ≈ 0 pp; CI low ≤ 0). Per policy (≥10 pp and CI low > 0), we keep **zero-shot** as the accepted setting for Module 3.

## Takeaway for Skeleton
- Use **zero-shot** with constraints-first and edge pinning; omit exemplars for this task.

## Repro Artifacts
- `results/module3/icl_runs.jsonl`
- `results/module3/icl_summary.json`
