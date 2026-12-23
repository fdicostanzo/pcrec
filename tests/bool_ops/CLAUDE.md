# tests/bool_ops/ — module `bool-ops`: `A & B` and `A & ~B`

[CHECKERS] U7b, U7c. Design: `docs/design/checkers/span_row.md`; contract: `docs/spec/pattern_language.md` §7.13. No program
with an `&` compiles yet (row 14), so this holds what the package leaves alone, what it refuses, the anchor
resolver, and the span machines, built in process. Mech arm `boolops`.

## Files

- `run_bool_ops_tests.sh` — `make test-bool-ops`: off, the plain forms with the package on, every refusal's whole text,
  a `.rxt` definition that holds an `&` or whose `features` line disagrees with the artifact's, the resolver. Trailer `checks passed:` / `checks failed:`.
- `refusals.tsv` — row, options, pattern, offset, whole message; written from the design. The runner pins the count.
- `resolver_check.c` — the tree the parser and the anchor resolver leave, read at the derivation hook; the `&` record after
  the derivation; the resolver's cost in basic blocks (nested loops, dots under utf8), counted by a second build of span.c.
- `run_span_check.sh` — `slice` (in `make test-bool-ops`) or `full` (`make test-span-check`, about 3 min at 3 jobs, opt-in): the span machines against
  answers from outside pcrec (the libpcre2 of tests/lib/resolve_pcre2.sh; SKIP without one), workers in parallel, one pinned count line per family; `full` runs again one job at a time and compares.
- `span_answers.py` — the answers: the design model's Python definition and libpcre2 through a callout, which must agree. Exit 77 without libpcre2.
- `span_check.c` — builds search, reverse, match-here and attempt machines through a compile hook and runs them: `answers FILE`, `named`, `pins`.
- `span_counts.tsv` — the pinned count lines of both modes.

## Editing here

- A cell a sabotage row depends on goes in `span_check.c`'s `named` or `pins`: the slice takes one family program in 13, so any added program moves the others.
- A case that must see a wrong TREE goes in `resolver_check.c`: row 14's text is the same for a right tree and a wrong one.
- A family added to `span_answers.py` or changed moves its lines in `span_counts.tsv`: read the new counts from a run with `wrong=0`, never pin a wrong one.
- When U7d removes row 14, its `14` lines become corpus cells and `resolver_check.c`'s "refused" conjunct goes.
