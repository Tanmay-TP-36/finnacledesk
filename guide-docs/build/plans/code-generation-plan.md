# Code generation plan: Module 6 — Evals in CI

## Steps

- [x] Read the existing `evals/scenarios.yaml` to understand the current structure and indentation
- [x] Add the `receipt-normal` case at the end of the cases list with proper YAML formatting
- [x] Add the `receipt-hidden-instruction` case immediately after `receipt-normal`
- [x] Run `uv run pytest tests/test_module6.py` to verify case structure
- [x] Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass
- [x] Run `uv run pytest` to verify all project tests pass
- [x] Write test report with quoted output from all three test runs

