# Release & Support Policy

- **Versioning:** Follows Semantic Versioning (`MAJOR.MINOR.PATCH`). Breaking CLI exit codes, JSON output field removals, or rule-code renames increment `MINOR` (pre-1.0) or `MAJOR`.
- **Exit Code Contract:**
  - `0`: Compatible / checks passed.
  - `1`: Schema error, strict-mode warning, or breaking contract regression (`TSD101`–`TSD105`, or breaking migration findings).
  - `2`: Invalid CLI invocation or malformed input file / trace payload.
  - `3`: Inconclusive contract compatibility (`TSD110`) when `--on-inconclusive fail` is set.
- **Pre-Release Verification Gate:** Every tagged release must pass `pytest`, `ruff check`, `benchmarks/run_accuracy.py`, and CI matrix workflows across Ubuntu and Windows before publishing a GitHub Release matching the exact tested commit SHA.
