## Summary
<!-- Briefly describe what this PR changes and why. -->

## Related issue
<!-- e.g., Closes #12 -->

## Test plan & edge cases
- [ ] Covered positive case and explicit negative control
- [ ] Covered both `--direction input` and `--direction output` (if touching `diff` rules)
- [ ] Kept zero external runtime dependencies in `pyproject.toml`

## Local verification
- [ ] `ruff check src tests benchmarks`
- [ ] `pytest -q`
- [ ] `python benchmarks/run_accuracy.py` (if touching corpus or `diff` classification)
