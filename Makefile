# Makefile for LLM Prompting Core

.PHONY: guard reproduce-module3 test-determinism validate-profiles test-ollama test-helm test-mmlu

# Run ICL guard policy check
guard:
	python ci/guard_icl_policy.py --path results/module3/icl_summary.json

# Reproduce Module 3 ICL experiment
reproduce-module3:
	rm -f results/module3/icl_runs.jsonl results/module3/icl_summary.json || true
	python scripts/run_icl_ablation.py --model EleutherAI/pythia-410m --device cpu --max_samples 50 --seeds 1 2 3 4 5 --end_marker END_OF_INSTRUCTIONS
	python scripts/analyze_module3.py --runs results/module3/icl_runs.jsonl --out results/module3/icl_summary.json
	python ci/guard_icl_policy.py --path results/module3/icl_summary.json

# Run determinism smoke test
test-determinism:
	python tools/run_prompt.py --profile deterministic --seeds 42 43 44 45 46 --prompt tests/inputs/ping.txt
	python tools/check_determinism.py --glob "artifacts/deterministic/seed_*.json" --key response

# Validate profile configurations
validate-profiles:
	python tools/validate_profiles.py

# Test Ollama connection
test-ollama:
	python tools/ollama_ping.py --model llama3:8b

# Test HELM integration
test-helm:
	python tools/run_helm.py --profile deterministic --subset sanity

# Test MMLU integration  
test-mmlu:
	python tools/run_mmlu.py --profile deterministic --subjects 5

# Run all QA tests
qa: validate-profiles test-determinism test-ollama test-helm test-mmlu guard

# Clean artifacts
clean:
	rm -rf artifacts/
	rm -rf tmp/

# Install dependencies
install:
	pip install -r env/requirements.txt

doctor:
	python tools/doctor.py

# Ablate exemplars and print mini table (0-shot vs 1-shot vs 2-shot)
ablate-exemplars:
	python tools/ablate_exemplars.py --mode one --seeds 42 43 44 45 46 --out results/module3

# Golden bundle for Module 3
golden-module3:
	mkdir -p releases/golden-module3
	cp prompts/skeleton.txt releases/golden-module3/
	cp configs/decoding.yaml releases/golden-module3/
	cp configs/tokens.yaml releases/golden-module3/
	cp results/module3/icl_runs.jsonl releases/golden-module3/ || true
	cp results/module3/icl_summary.json releases/golden-module3/ || true

# Module 4 — Long-Context REQ Extraction
lab-longctx:
	python tools/run_longctx.py --prompt prompts/longctx/optimized_zero_shot.txt --doc data/longctx/dev.txt --seeds 42 43 44 45 46 --out results/module4/opt
	python tools/validate_longctx.py "results/module4/opt/out_seed*.out"

sweep-position:
	python tools/run_longctx.py --prompt prompts/longctx/mid_variant.txt --doc data/longctx/dev.txt --seeds 42 43 44 45 46 --out results/module4/mid
	python tools/validate_longctx.py "results/module4/mid/out_seed*.out"
	$(MAKE) score-longctx
	python tools/aggregate_longctx.py --opt_scored results/module4/opt/scored.json --mid_scored results/module4/mid/scored.json --out results/module4/pos_sweep.json

score-longctx:
	python tools/score_longctx.py --dir results/module4/opt --gold data/longctx/gold.txt --out results/module4/opt/scored.json
	python tools/score_longctx.py --dir results/module4/mid --gold data/longctx/gold.txt --out results/module4/mid/scored.json

# Capstone — Production-grade submission
capstone-run:
	python tools/capstone_run.py --track $(TRACK) --dir capstone/$(STUDENT) --profile deterministic --seeds 42 43 44 45 46

capstone-score:
	python tools/capstone_score.py --track $(TRACK) --dir capstone/$(STUDENT)

capstone-guard:
	python tools/capstone_guard.py --track $(TRACK) --dir capstone/$(STUDENT)

capstone-all: capstone-run capstone-score capstone-guard

# Mapping (line-per-sample outputs)
capstone-run-mapping:
	python tools/capstone_run.py --track mapping --dir capstone/$(STUDENT) --profile deterministic --seeds 42 43 44 45 46

capstone-score-mapping:
	python tools/capstone_score.py --track mapping --dir capstone/$(STUDENT) --split optimized --out capstone/$(STUDENT)/results/scored_optimized.json
	python tools/capstone_score.py --track mapping --dir capstone/$(STUDENT) --split baseline  --out capstone/$(STUDENT)/results/scored_baseline.json

# Agentic (strict JSON)
capstone-run-agentic:
	python tools/run_agentic.py --prompt capstone/$(STUDENT)/prompts/optimized.txt \
		--scenario capstone/$(STUDENT)/data/dev.txt \
		--out capstone/$(STUDENT)/runs/optimized --seeds 42 43 44 45 46

# Prompt refiner — improve a student's prompt
refine-prompt:
	python tools/prompt_refiner.py --in $(IN) --out $(OUT) --model $(MODEL)

# Help
help:
	@echo "Available targets:"
	@echo "  guard              - Run ICL guard policy check"
	@echo "  reproduce-module3  - Reproduce Module 3 ICL experiment"
	@echo "  test-determinism  - Run determinism smoke test"
	@echo "  validate-profiles  - Validate profile configurations"
	@echo "  test-ollama       - Test Ollama connection"
	@echo "  test-helm         - Test HELM integration"
	@echo "  test-mmlu         - Test MMLU integration"
	@echo "  qa                - Run all QA tests"
	@echo "  lab-longctx       - Run Module 4 optimized prompt"
	@echo "  sweep-position    - Run Module 4 position sweep"
	@echo "  score-longctx     - Score Module 4 outputs"
	@echo "  capstone-run      - Run capstone (TRACK=mapping|longctx|agentic STUDENT=<id>)"
	@echo "  capstone-score    - Score capstone (TRACK=... STUDENT=...)"
	@echo "  capstone-guard    - Check capstone gates and acceptance (TRACK=... STUDENT=...)"
	@echo "  capstone-all      - Run, score, and guard capstone"
	@echo "  clean             - Clean artifacts and temp files"
	@echo "  install           - Install dependencies"
	@echo "  mentor            - Run Prompt Mentor CLI"

mentor:
	python tools/mentor.py $(PROMPT) --interactive --domain $(DOMAIN)

# Prompt Gallery (generate from Mentor)
gallery:
	# Mapping
	python tools/mentor.py prompts/gallery/01_mapping/before.txt --domain mapping --outdir prompts/gallery/01_mapping --fixed-names || true
	# Long-context
	python tools/mentor.py prompts/gallery/02_longctx/before.txt --domain longctx --outdir prompts/gallery/02_longctx --fixed-names || true
	# Agentic
	python tools/mentor.py prompts/gallery/03_agentic/before.txt --domain agentic --outdir prompts/gallery/03_agentic --fixed-names || true
	# Classification
	python tools/mentor.py prompts/gallery/04_classification/before.txt --domain general --outdir prompts/gallery/04_classification --fixed-names || true
	# Structured extraction
	python tools/mentor.py prompts/gallery/05_structured/before.txt --domain general --outdir prompts/gallery/05_structured --fixed-names || true
	# Summarization
	python tools/mentor.py prompts/gallery/06_summarization/before.txt --domain general --outdir prompts/gallery/06_summarization --fixed-names || true
	# Safety/feasibility
	python tools/mentor.py prompts/gallery/07_safety/before.txt --domain general --outdir prompts/gallery/07_safety --fixed-names || true
	# Codegen (deterministic)
	python tools/mentor.py prompts/gallery/08_codegen/before.txt --domain general --outdir prompts/gallery/08_codegen --fixed-names || true
	@echo "[ok] gallery refreshed"
# usage:
# make mentor PROMPT=/path/to/prompt.txt DOMAIN=mapping
