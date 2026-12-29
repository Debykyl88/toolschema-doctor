# Benchmark Methodology

All benchmarks live in `benchmarks/` and run completely offline without network calls or LLM APIs:

1. **Performance & Memory (`benchmarks/run_performance.py`):**
   - Environment: Python 3.12+ stdlib `time.perf_counter()` and `tracemalloc` peak memory tracking.
   - Protocol: `3` warmup iterations followed by `20` timed trials.
   - Percentile definition: nearest-rank percentile (`math.ceil(p / 100 * n) - 1`, so index `18` out of `20` for `p95`, avoiding off-by-one maximum bias).
   - Workloads: 100 synthetic schemas (`audit_tools`, `normalize_tool`, `diff_tools`) and all labeled pairs in `benchmarks/corpus/`.
2. **Contract Regression Corpus (`benchmarks/run_accuracy.py` & `benchmarks/corpus/`):**
   - Consists of **40 curated author-labeled schema pairs** spanning OpenAI, Claude, Gemini, and MCP, `input` and `output` directions, constraints, `$ref` recursion, structured `anyOf`, and unsupported combinators (`oneOf`/`allOf`/`not`/unresolved `$ref`).
   - Metrics reported via a full **3×3 confusion matrix** (`compatible` / `breaking` / `inconclusive`): `breaking_precision`, `breaking_recall`, `false_compatible_rate` (missed breaking regressions), `inconclusive_rate`, `analysis_coverage`, `conservative_inconclusive` (compatible cases flagged inconclusive rather than breaking), failure JSON-path location accuracy, and explicit `TSD110` detection rate.
   - Scope disclaimer: The corpus measures regression consistency across known patterns created alongside the test suite; independent external validation on arbitrary wild schemas remains ongoing work.
3. **Property & External Reference Oracle (`tests/test_differential_and_properties.py`, `tests/test_external_reference_oracle.py`):**
   - Verifies reflexivity (`diff(S, S) == []`), property/required permutation invariance, corpus schema validity, and bidirectional witness soundness (`300` randomized pairs across `input` and `output` directions) against both an internal evaluator and `jsonschema.Draft202012Validator` as an independent standards-based reference oracle.
