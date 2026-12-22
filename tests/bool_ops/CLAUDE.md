# tests/bool_ops/ — module `bool-ops`: `A & B` and `A & ~B`

[CHECKERS] U7b. Design: `docs/design/checkers/span_row.md`; contract: `docs/spec/pattern_language.md` §7.13. No program
with an `&` compiles yet (row 14), so this holds what the package leaves alone, what it refuses, and the anchor
resolver. Mech arm `boolops`.

## Files

- `run_bool_ops_tests.sh` — `make test-bool-ops`: off, the plain forms with the package on, every refusal's whole text,
  a `.rxt` definition that holds an `&`, the resolver. Trailer `checks passed:` / `checks failed:`.
- `refusals.tsv` — row, options, pattern, offset, whole message; written from the design. The runner pins the count.
- `resolver_check.c` — the tree the anchor resolver leaves, read at the derivation hook; its cost on nested loops.

## Editing here

- When U7d removes row 14, its `14` lines become corpus cells and `resolver_check.c`'s "refused" conjunct goes.
