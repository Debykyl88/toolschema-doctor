# Architecture Decision Records (ADRs)

## ADR-001: Direction-Aware Contract Compatibility (`input` vs `output`)

- **Context:** JSON Schema changes cannot be judged safely without knowing data flow direction. Changing `integer` to `number`, widening `multipleOf` (`10 -> 5`), or relaxing `pattern`/`const`/`uniqueItems` is non-breaking for callers supplying inputs, but breaks downstream consumers parsing tool outputs.
- **Decision:** Require explicit `direction: Literal["input", "output"]` (CLI `--direction input|output`, defaulting to `input`). Input checks enforce contravariance (`old <= new`); output checks enforce covariance (`new <= old`).
- **Consequences:** Doubles test surface across constraint comparisons while preventing silent false negatives on output schemas.

## ADR-002: Dedicated Exit Code `3` for Inconclusive Compatibility (`--on-inconclusive`)

- **Context:** Tools using unsupported combinators (`oneOf`, `allOf`, `not`) or unresolvable `$ref` pointers previously emitted `TSD110` warnings that passed default CI checks (`exit 0`). High-risk production releases need a distinguishable gate without conflating uncertainty with confirmed breaking changes (`1`) or CLI usage/load errors (`2`).
- **Decision:** Keep default `--on-inconclusive warn` (`exit 0` unless `--strict`), support `--on-inconclusive pass`, and return distinct exit code **`3`** under `--on-inconclusive fail` whenever `inconclusive_count > 0` and no breaking errors override it.
- **Consequences:** CI workflows can branch cleanly (`if [ $rc -eq 3 ]; then ...`) to require manual schema review on unsupported compositions.

## ADR-003: Exact `Decimal` Divisibility & Boolean-Safe `const` Equality

- **Context:** Floating-point modulo arithmetic (`0.5 % 0.1` in IEEE-754) and Python's `1 == True` equality create subtle bugs in static schema analysis (`multipleOf: 0.1` vs `0.5`, `const: 1` vs `const: true`).
- **Decision:** Compute `multipleOf` divisibility using `Decimal(str(...))` remainder arithmetic, compare `const` values using `_json_equal()` with explicit `bool` vs `int` distinction, and infer effective JSON primitive types when `const` omits `"type"`.
- **Consequences:** Eliminates binary floating-point false positives and Python bool/int collisions with zero external dependencies.
