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

> **Decision (audit-friendly):** Adopt **front+edge-pin** zero-shot prompt as production for long-context REQ extraction. Position sweep shows **positive Δ** with deterministic decoding; NFC/no-NBSP and exact literals enforced. This matches course policy: keep only features with statistically positive gains (positioning), and maintain strict tokenization/decoding controls.

## Notes
- Any ICL exemplars are omitted by default; format policy is fully specified in constraints.
- If future datasets differ, rerun `lab-longctx` and `sweep-position` and record Δ.


