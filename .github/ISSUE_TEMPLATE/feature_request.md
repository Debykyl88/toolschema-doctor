---
name: Enhancement / compatibility feature
about: Propose a schema compatibility rule, benchmark improvement, or CLI feature
title: ""
labels: ["enhancement"]
---

## Problem
Explain the contract compatibility, evaluation, or CLI workflow gap and why existing tools or flags do not cover it.

## Proposed behavior
- Describe expected diagnostics, CLI interface, or Python API additions.
- Specify `input` vs `output` contract direction behavior if touching `diff`.

## Suggested files
- `src/toolschema_doctor/...`
- `tests/...`

## Acceptance criteria
- Unit tests + negative controls added under `tests/`.
- `ruff check src tests benchmarks` and `pytest -q` pass with zero runtime dependencies.
