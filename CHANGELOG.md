# Changelog

All notable changes to this project will be documented in this file.

## [v1.1-skeleton] - 2024-10-08

### Added
- **Configuration System**: Enhanced decoding profiles (default, deterministic, creative) with distinct sampling strategies
- **Core Framework**: Evaluation modules (HELM, MMLU), instrumentation utilities, and Ollama client integration
- **Data & Scripts**: Comprehensive analysis scripts for modules 0-3, attention/FFN ablation studies, and ICL evaluation
- **Reporting System**: Results tracking, report templates, and experimental data management
- **QA Tools**: Determinism smoke tests, profile validation, and ICL guard policy
- **CI/CD**: GitHub Actions workflow for automated QA checks
- **Reproducibility**: Results manifest, prompt variants tracking, and seed tables
- **Module 3**: Adopted zero-shot format-first prompt with policy-only exemplars; Δ≈0 pp observed; zero-shot accepted per ICL guard policy
- **Module 4**: Adopted **front+edge-pin** zero-shot; Δ=+100 pp (CI95=[100,100]) on long-context REQ extraction; NFC/no-NBSP and exact literals enforced; mid-prompt variant fails

### Changed
- **Prompt Skeleton**: Enhanced constraint reinforcement in EDGE-PIN section
- **Environment**: Cleaned up configuration file formatting
- **Logging**: Properly managed runtime logs and temporary files

### Fixed
- **Profile Leaks**: Ensured deterministic evaluation paths for all assessment runs
- **Runner Drift**: Confirmed all evaluation runners set stop tokens and seeds
- **ICL Policy**: Implemented guard with ≥10 pp threshold and CI lower bound validation

### Security
- **Dependencies**: Updated all packages to latest compatible versions
- **Configuration**: Added validation for decoding parameters

## [v1.0-initial] - 2024-10-02

### Added
- Initial project structure
- Basic configuration files
- Core evaluation framework
- Module 0-3 analysis scripts
- Initial experimental results
