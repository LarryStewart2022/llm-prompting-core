# Module 4 — Long-Context REQ Extraction

## Objective
Extract only the requirement lines within focus spans `[REQ_START]…[REQ_END]` from a long document and output a Markdown list of requirement titles (or `NONE` if no spans). Demonstrate that **front+edge-pin** outperforms **mid-prompt** positioning and that NFC/no-NBSP + exact literals reduce variance.

## Setup
- **Prompt A (optimized zero-shot):** `prompts/longctx/optimized_zero_shot.txt`
- **Prompt B (mid variant):** `prompts/longctx/mid_variant.txt`
- **Document:** `data/longctx/dev.txt` (NFC normalized; no NBSP)
- **Decoding profile:** deterministic (`t=0.0, top_p=1.0, stop=["END_OF_INSTRUCTIONS"], seed=42..46`)
- **Seeds:** 42, 43, 44, 45, 46

## Results
- `results/module4/opt/summary.json` — front+edge-pin outputs
- `results/module4/mid/summary.json` — mid variant outputs
- `results/module4/pos_sweep.json` — aggregate (acc_opt, acc_mid, delta_pp)

### Position Sweep Summary
- acc_opt: 1.000
- acc_mid: 0.000
- delta_pp: +100.0
- ci_95: [100.0, 100.0]
- seeds: 5 / 5

> **Decision:** Adopt **front+edge-pin** zero-shot prompt for long-context REQ extraction. With deterministic decoding and token discipline (NFC, no-NBSP, exact literals), the optimized prompt (verbatim "Req:" line selection) achieved **1.00 mean accuracy** across seeds, while the mid-prompt variant achieved **0.00**. Position sweep shows **Δ=+100.0 pp**, **CI95=[100.0,100.0]** (n_seeds=5/5). This directly demonstrates the primacy/recency advantage (edge-pin) and the importance of explicit selection rules in long contexts. Per policy, we retain only features with statistically positive gains and strict reproducibility.

## Notes
- Any ICL exemplars are omitted by default; format policy is fully specified in constraints.
- If future datasets differ, rerun `lab-longctx` and `sweep-position` and record Δ.


