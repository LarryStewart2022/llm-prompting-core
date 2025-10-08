## Module 0–2 lock-ins

- Delimiter: `###`
- End marker(s): `### END`, `<END>`
- Default decoding profile: nucleus with top_p=1.0, temperature=0.2, max_new_tokens=256
- Deterministic: greedy (do_sample=false, temperature=0.0)
- Creative: temperature=0.7, top_p=0.95
- Edge pinning: Enabled (repeat critical constraint near the end of prompt)

### Evidence
- Module 0 decoding variance summary pointed to lowest variance among nucleus settings at `top_p=1.0, temp=0.2`.
- Module 2 analysis: end >= middle by heuristic; recommend edge pinning.

### Artifacts
- tmp/module0/tokenize_audit.jsonl
- tmp/module0/decoding_sweep.jsonl
- tmp/module0/analysis_summary.json
- tmp/module1/logit_lens.json
- tmp/module1/ffn_ablation.json
- tmp/module2/position_sweep.jsonl
- tmp/module2/analysis_summary.json

### Module 0–2 Example Notes

- Tokenization audit example outputs in `results/module0/`
- Decoding sweep sample configs in `configs/decoding.yaml`
- Position sweep outputs in `results/module2/`

