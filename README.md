## llm-prompting-core (Modules 0–3)

### Setup (Windows + conda)
1. Create env:
   - PowerShell:
     ```powershell
     conda env create -f env/environment.yml
     conda activate llm-prompting-core
     ```
2. If needed, install pip deps:
   ```powershell
   pip install -r env/requirements.txt
   ```

### Data
- Module 0 dev set: edit `data/dev.jsonl` (≈100 lines): one JSON per line: `{ "id": "...", "prompt": "..." }`.
- Long filler at `data/long_context/filler.txt`.
- Or auto-generate Module 0 dev set:
  ```powershell
  python scripts/generate_dev.py --n 120 --out data/dev.jsonl
  ```
- Module 3 dev set (ICL): edit `data/icl/dev.jsonl` (JSONL with `{ "id", "input", "label" }`), or generate a 200-example set with confounders:
  ```powershell
  python scripts/generate_icl_dev.py --n 200 --out data/icl/dev.jsonl
  ```

### Run Module 0
```powershell
python scripts/tokenize_audit.py --model EleutherAI/pythia-160m --input data/dev.jsonl
python scripts/decoding_sweep.py --model EleutherAI/pythia-160m --prompts data/dev.jsonl --greedy
```
Then analyze and pick delimiter/decoding config:
```powershell
python scripts/analyze_module0.py --token_audit results/module0/tokenize_audit.jsonl --decoding results/module0/decoding_sweep.jsonl --out results/module0/analysis_summary.json
```

### Run Module 1
```powershell
python scripts/logit_lens_probe.py --prompt "Q: Capital of France? A:"
python scripts/ffn_ablation.py --prompt "Q: Capital of France? A:"
```
Optional deeper probes (as needed):
```powershell
# Layerwise next-token view via logit-lens
python scripts/commit_probe_logitlens.py --model pythia-160m --prompt "Q: Capital of France? A:" --target_id 7785 --out tmp/module1/commit_probe.paris.json

# Attention-only ablation at chosen layer(s)
python scripts/attn_ablation.py --model pythia-160m --prompt "Q: Capital of France? A:" --layers -1 -2 --target_id 7785 --out tmp/module1/attn_ablation.json
```

### Run Module 2
```powershell
python scripts/position_sweep.py --model EleutherAI/pythia-160m --core_instruction "Answer the question at the end succinctly."
```
Analyze for edge pinning:
```powershell
python scripts/analyze_module2.py --position_results results/module2/position_sweep.jsonl --out results/module2/analysis_summary.json
```

### Run Module 3 (ICL ablations)
```powershell
# 0) Ensure decoding is pinned (see configs/decoding.yaml) and delimiter set (configs/tokens.yaml)
# 1) Prepare ICL data and exemplars
#    data/icl/dev.jsonl and prompts/examples/fewshot.jsonl

# 2) Run ICL ablations (0/1/2-shot, all orders for 2-shot, multi-seed)
python scripts/run_icl_ablation.py ^
  --model EleutherAI/pythia-410m ^
  --dev data/icl/dev.jsonl ^
  --exemplars prompts/examples/fewshot.jsonl ^
  --decoding configs/decoding.yaml ^
  --shots 0 1 2 ^
  --seeds 1 2 3 4 5 ^
  --out results/module3/icl_runs.jsonl

# 3) Analyze and pick best (by mean accuracy, tie-break by stdev)
python scripts/analyze_module3.py ^
  --runs results/module3/icl_runs.jsonl ^
  --out results/module3/icl_summary.json
```
Decision rule:
- Keep exemplars if any 1–2-shot config improves mean accuracy and maintains low stdev across seeds/orders.
- Omit exemplars if gains are negligible or variance increases.

### Configs
- `configs/decoding.yaml`, `configs/eval.yaml`, `configs/paths.yaml`, `configs/tokens.yaml`

### Results and Reports
- Outputs under `results/module{0,1,2,3}/`
- Write-ups in `reports/`

### QA and Reproducibility

**Quick QA Tests:**
```powershell
# Run all QA checks
make qa

# Individual tests
make guard              # ICL policy check
make test-determinism   # Determinism smoke test
make validate-profiles  # Profile validation
make test-ollama        # Ollama connection test
```

**Reproduce Module 3 ICL Experiment:**
```powershell
make reproduce-module3
```

**Profile Configuration:**
- **Deterministic**: `do_sample=false`, `temperature=0.0` (for evaluation)
- **Default**: `temperature=0.2`, `top_p=1.0` (balanced)
- **Creative**: `temperature=0.7`, `top_p=0.95` (high diversity)

**ICL Guard Policy:**
- Exemplars allowed only if Δ ≥ 10 pp AND 95% CI lower bound > 0
- Current Module 3 result: **OMIT** exemplars (Δ = 5.6 pp < threshold)

### Capstone — Production-Grade Submission

**Choose one track**: mapping | longctx | agentic

**Quick Start:**
```powershell
# Copy template
cp -r capstone/template capstone/<your_id>

# Fill in prompts and data, then run:
make capstone-all TRACK=<mapping|longctx|agentic> STUDENT=<your_id>

# Must print: ✅ [PASS] Capstone meets all acceptance criteria.
```

**Documentation:**
- **Overview**: `capstone/README.md` — Tracks, acceptance thresholds, Gates 0-7
- **Quick Reference**: `capstone/QUICK_REFERENCE.md` — Student cheat sheet
- **Deployment**: `CAPSTONE_SUMMARY.md` — Complete framework documentation
- **Example**: `releases/v1.1-skeleton/module4/` — Passing longctx submission (Δ=+100 pp)

**Tooling:**
- `tools/capstone_run.py` — Universal runner (baseline + optimized across seeds)
- `tools/capstone_score.py` — Track-specific scoring (exact-match or schema validation)
- `tools/capstone_guard.py` — Acceptance gate enforcer (Gates 0-7 + evidence)

**Acceptance Criteria:**
- **Mapping**: Δ ≥ 10 pp vs baseline, CI95 lower bound > 0, all Gates 0-7 PASS
- **Longctx**: Δ > 0 (front+edge > mid), CI95 lower bound > 0, all Gates 0-7 PASS
- **Agentic**: 100% schema-valid outputs, all Gates 0-7 PASS

### Notes
- GPU runs: use your CUDA-enabled conda environment and set `torch_dtype=float16` (already supported in scripts). Limit `max_new_tokens` (64–128) for speed.
- Module 1 may yield diffuse commitment on small checkpoints; policies (constraints-first + edge pinning) remain valid even without a single causal layer.
- **All evaluation runs use deterministic profile** unless explicitly testing sampling behavior.

### Model install (Ollama)
```bash
ollama pull gpt-oss:latest   # or your chosen model
```

### Python version

* Tested on **Python 3.10.x**. Use `pyenv` or your environment manager to match.

## Prompt Mentor (review → clarify → rewrite → verify)

Run a student's prompt through the research-aligned evaluator and rewriter. Optional interactive clarifications if intent/feasibility/output contract is unclear.

```bash
# non-interactive (one-shot critique + perfected prompt)
python tools/mentor.py path/to/student_prompt.txt

# interactive (ask clarifying questions)
python tools/mentor.py path/to/student_prompt.txt --interactive

# with a domain adapter (adds the right output contract)
python tools/mentor.py path/to/student_prompt.txt --domain mapping
```

Outputs (in `outputs/`):

- *_report.txt — Gates 0–7 review (fail/pass, redlines, ablation plan)
- *_questions.txt — (if interactive) clarifications captured
- *_perfected.md — final, skeleton-compliant, deterministic prompt
- *_verification.txt — dry evaluation of the perfected prompt

> Tip: If the Mentor asks clarifying questions, answer them concisely (e.g., "SIMULATE; strict JSON schema {...}; UNKNOWN when missing"). The more precise your answers, the stronger the final prompt. If your task matches a domain, pass `--domain mapping|longctx|agentic` to automatically add the correct output contract.

*See `prompts/gallery/` for 8 before/after examples produced by the Mentor (with critiques and verification).* 

