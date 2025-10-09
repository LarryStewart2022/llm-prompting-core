# Makefile for LLM Prompting Core

.PHONY: guard reproduce-module3 test-determinism validate-profiles test-ollama test-helm test-mmlu

# Run ICL guard policy check
guard:
	python ci/guard_icl_policy.py --path results/module3/icl_summary.json

# Reproduce Module 3 ICL experiment
reproduce-module3:
	python scripts/run_icl_ablation.py --profile deterministic --seeds 1 2 3 4 5
	python scripts/analyze_module3.py
	python ci/guard_icl_policy.py --path results/module3/icl_summary.json

# Run determinism smoke test
test-determinism:
	python tools/run_prompt.py --profile deterministic --seeds 42 43 44 45 46 --prompt tests/inputs/ping.txt
	@echo "Checking determinism..."
	@if [ -d artifacts/deterministic ]; then \
		first_file=$$(ls artifacts/deterministic/seed_*.json | head -1); \
		for file in artifacts/deterministic/seed_*.json; do \
			if ! diff -q "$$first_file" "$$file" >/dev/null 2>&1; then \
				echo "ERROR: Non-deterministic output detected in $$file"; \
				exit 1; \
			fi; \
		done; \
		echo "✓ Determinism check passed - all outputs identical"; \
	fi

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
	@echo "  clean             - Clean artifacts and temp files"
	@echo "  install           - Install dependencies"
