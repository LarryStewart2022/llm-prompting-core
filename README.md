## llm-prompting-core (Modules 0–2 scaffold)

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
- Edit `data/dev.jsonl` (≈100 lines): one JSON per line: `{ "id": "...", "prompt": "..." }`.
- Long filler at `data/long_context/filler.txt`.
 - Or auto-generate dev set:
   ```powershell
   python scripts/generate_dev.py --n 120 --out data/dev.jsonl
   ```

### Run Module 0
```powershell
python scripts/tokenize_audit.py --model meta-llama/Llama-3-8b-instruct --input data/dev.jsonl
python scripts/decoding_sweep.py --model meta-llama/Llama-3-8b-instruct --prompts data/dev.jsonl --greedy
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

### Run Module 2
```powershell
python scripts/position_sweep.py --model meta-llama/Llama-3-8b-instruct --core_instruction "Answer the question at the end succinctly."
```
Analyze for edge pinning:
```powershell
python scripts/analyze_module2.py --position_results results/module2/position_sweep.jsonl --out results/module2/analysis_summary.json
```

### Configs
- `configs/decoding.yaml`, `configs/eval.yaml`, `configs/paths.yaml`, `configs/tokens.yaml`

### Results and Reports
- Outputs under `results/module{0,1,2}/`
- Write-ups in `reports/`

