---
name: Good first issue / enhancement
about: Propose a new provider rule, schema normalizer transform, or corpus example
title: ""
labels: ["good first issue", "help wanted"]
---

## Goal

Describe the provider compatibility rule, normalization improvement, or benchmark corpus case to add.

## Acceptance criteria

- Zero external runtime dependencies (Python 3.10+ stdlib only)
- Tests passing under `ruff check src tests` and `pytest -q`
- Explicit negative control and `input` vs `output` direction test cases included
