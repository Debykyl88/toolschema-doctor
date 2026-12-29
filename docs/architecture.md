# Architecture

`toolschema-doctor` is organized as a zero-dependency static pipeline separated into ingestion, compatibility rules, contract transformation, contract diffing, migration readiness replay, and CI output formatting:

```mermaid
flowchart LR
    CLI["cli.py (check / normalize / diff / migrate / budget)"] --> LOAD["loader.py (OpenAI, Claude, Gemini, MCP, Python AST)"]
    LOAD --> SPEC["models.py (ToolSpec, Diagnostic, ToolBudget)"]
    SPEC --> CHECK["checker.py (TSD001-TSD012)"]
    SPEC --> BUDGET["budget.py (Token & complexity footprint)"]
    CLI -->|"normalize --target"| NORM["normalizer.py ($ref inliner + target transforms)"]
    CLI -->|"diff --direction input|output"| DIFF["diff.py (TSD101-TSD110 + exit_code 0/1/2/3)"]
    CLI -->|"migrate --from --to"| MIG["migrate.py (cross-provider replay & HTML dashboard)"]
```

## Module Responsibilities

- `models.py`: Canonical dataclasses (`ToolSpec`, `Diagnostic`, `ToolBudget`, `AuditReport`, provider target constants).
- `loader.py`: Format auto-detection across OpenAI Chat/Responses tools, Anthropic `input_schema`, Gemini `FunctionDeclaration`, MCP `tools/list`, raw JSON Schema, and static Python AST `@tool` parsing.
- `checker.py`: Provider-specific static diagnostics (`TSD001`–`TSD012`) and `#/$defs` JSON Pointer resolution.
- `normalizer.py`: Lossless-where-possible schema normalization (inlining local `$ref`, enforcing OpenAI strict `additionalProperties: false` & nullable `required`, stripping banned Gemini keywords, converting nullable types).
- `diff.py`: Direction-aware contract regression engine (`input` contravariant vs `output` covariant), recursive `$ref` cycle termination, structured `anyOf` branch diffing, extended constraint rules (`pattern`, `multipleOf` via `Decimal`, type-safe `const`, `uniqueItems`, `dependentRequired`, schema-valued `additionalProperties`), and configurable `--on-inconclusive` CI policy (`warn`, `pass`, `fail` with exit code `3`).
- `migrate.py`: **Agent Migration Doctor** comparing source vs target provider constraints, estimating token deltas, and replaying historical tool-call argument logs against the target schema.
- `budget.py`: Deterministic token-footprint estimation and nesting/property/enum complexity bounds.
- `cli.py`: Single-binary CLI returning semantic exit codes (`0`, `1`, `2`, `3`) and formatting `text`, `json`, `github`, `sarif`, and standalone `--html` reports.
