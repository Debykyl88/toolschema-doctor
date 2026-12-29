# Known Failure Modes & Mitigation Strategies

| Failure Mode | Code | Direction / Target | How `toolschema-doctor` Handles It |
|---|---|---|---|
| Missing `additionalProperties: false` or omitted optional in `required` | `TSD004`, `TSD005` | `openai-strict` | Detected in `check`, auto-fixed in `normalize` (with nullable wrapping), flagged in `migrate` replay |
| Banned `$defs`/`$ref`/`default`/`pattern`/array `type` | `TSD006`, `TSD007` | `gemini` | Inlined or converted to `nullable: true`; unrepresentable empty objects flagged as post-normalization errors |
| Added `pattern` / tightened `multipleOf` / added `uniqueItems` | `TSD105` | `input` (or relaxed on `output`) | Caught via `_check_constraint_changes()` and `Decimal` divisibility check |
| Bool/int confusion in `const` or relaxed `const` on output | `TSD104`, `TSD105` | Both | `_json_equal()` distinguishes `True` vs `1`; `_extract_type_info()` infers type from `const` |
| Conditional requirements (`dependentRequired`) added on input / dropped on output | `TSD103` | Both | Per-trigger set comparison at `$.dependentRequired.<trigger>` |
| Typed `additionalProperties` schema narrowed or relaxed | `TSD105` (recursive) | Both | Recurses into schema-valued `additionalProperties` with path `$.additionalProperties...` |
| Recursive `$ref` cycles | Termination guard | Both | `visited` pair tracking + `_MAX_DIFF_DEPTH` guarantees termination without infinite loops |
| Unsupported combinators (`oneOf`, `allOf`, `not`) or unresolved `$ref` | `TSD110` | Both | Emits explicit inconclusive diagnostic; fails with exit code `3` under `--on-inconclusive fail` |
