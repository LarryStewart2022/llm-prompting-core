# Module 3 — In-Context Learning (ICL) Ablations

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
- **Rationale:** Although 1-shot improved mean accuracy by **+6 pp** vs zero-shot, absolute accuracy remains low and below our adoption threshold (≥10 pp gain with low variance). We therefore prefer zero-shot with constraints-first + edge-pinning for simplicity and stability.

## Takeaway for Skeleton
- Use **zero-shot** with constraints-first and edge pinning; omit exemplars for this task.

## Repro Artifacts
- `results/module3/icl_runs.jsonl`
- `results/module3/icl_summary.json`
