# tests/bool_ops/ — module `bool-ops`: `A & B` and `A & ~B`

[CHECKERS] U7b to U7d. Design: `docs/design/checkers/span_row.md`; contract: `docs/spec/pattern_language.md` §7.13. What the
package leaves alone, what it refuses, the anchor resolver, the span machines built in process, and the emitted C run against
libpcre2. Mech arm `boolops`.

## Files

- `run_bool_ops_tests.sh` — `make test-bool-ops`: off, the plain forms with the package on, every refusal's whole text,
  the programs beside the refusals, the size limits, what a build costs, a `.rxt` definition that holds an `&` or whose `features`
  line disagrees with the artifact's, the resolver, both slices of the span check. Trailer `checks passed:` / `checks failed:`.
- `refusals.tsv` — row, options, pattern, offset, whole message; written from the design. The runner pins the count.
- `runs.tsv` — programs next to a refusal that must compile: options, pattern, and answers written by hand.
- `limits.tsv` — one or two programs per size limit: the one that builds, and the whole message of the one that does not.
- `resolver_check.c` — the tree the parser and the anchor resolver leave, read at the derivation hook; the `&` record after
  the derivation; the resolver's cost in basic blocks (nested loops, dots under utf8), counted by a second build of span.c.
- `run_span_check.sh` — `slice` and `emit-slice` (in `make test-bool-ops`), `full` and `emit-full` (`make test-span-check`, opt-in): the span machines, or
  with `emit-` the generated C, against answers from outside pcrec (the libpcre2 of tests/lib/resolve_pcre2.sh; SKIP without one), workers in parallel, one pinned count line per family; the `emit-` runs also count the routes the artifacts stamp and are red on a zero; `full` runs again one job at a time and compares.
- `span_answers.py` — the answers: the design model's Python definition and libpcre2 through a callout, which must agree. Exit 77 without libpcre2.
- `span_check.c` — builds search, reverse, match-here and attempt machines through a compile hook and runs them: `answers FILE`, `named`, `pins`.
- `emit_check.c`, `emit_drive.h` — writes the generated C of every program of an answer file, and the driver that file ends with: search, match at each start, find-all, whole.
- `span_counts.tsv` — the pinned count lines of the four modes.

## Editing here

- A cell a sabotage row depends on goes in `span_check.c`'s `named` or `pins`: the slice takes one family program in 13, so any added program moves the others.
- A case that must see a wrong TREE goes in `resolver_check.c`.
- A program that must take a certain search route goes in `span_answers.py`'s `route` family, which every run takes whole.
- A family added to `span_answers.py` or changed moves its lines in `span_counts.tsv`: read the new counts from a run with `wrong=0`, never pin a wrong one.
