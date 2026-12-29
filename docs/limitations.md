# Scope & Limitations

1. **Static Heuristic Regex Comparison (`pattern`):** Comparing arbitrary regular expressions for language inclusion (`L(P1) <= L(P2)`) is undecidable in general and non-trivial even for restricted subsets. `toolschema-doctor` safely allows pattern removal on input (or pattern addition on output) and flags any addition/modification on input (or removal/modification on output) as `TSD105` unless the pattern string is unchanged.
2. **`oneOf`, `allOf`, and `not` Combinators:** Unchanged `oneOf`/`allOf`/`not` nodes pass when structurally identical; modified nodes intentionally emit `TSD110` (inconclusive) rather than guessing subschema equivalence. Use `--on-inconclusive fail` (exit code `3`) in strict pipelines.
3. **Token Estimation:** Token counts use a deterministic character/word heuristic (`~3.8` chars/token) so CI pipelines remain zero-dependency; exact billing counts vary slightly by provider BPE tokenizer.
4. **Static Python AST Inspection:** `@tool` extraction parses AST literals and type annotations statically without executing target modules; runtime-computed Pydantic schemas should be exported to JSON first.
5. **Independent Corpus Provenance:** The 40-pair regression corpus in `benchmarks/corpus/` is author-curated for regression testing rather than an externally sampled production benchmark.
