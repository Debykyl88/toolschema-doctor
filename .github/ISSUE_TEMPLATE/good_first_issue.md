---
name: Good first issue / test or rule addition
about: Propose a beginner-friendly test case, diagnostic improvement, or doc example
title: ""
labels: ["good first issue", "help wanted"]
---

## Problem
Describe the missing test case, edge case, or contributor task.

## Expected behaviour
- Bullet 1
- Bullet 2

## Suggested files
- `tests/...`
- `src/toolschema_doctor/...` (if required)

## Acceptance criteria
- Add regression tests or examples covering positive and negative controls (and `input` / `output` directions if applicable).
- `ruff check src tests benchmarks` and `pytest -q` pass cleanly.
- Zero external runtime dependencies (`pyproject.toml` `dependencies = []` unchanged).
- Include a brief explanation of your changes in the pull request.

## Getting started
First-time contributors are welcome. Comment below if you would like to work on this issue — happy to help with setup and review!
