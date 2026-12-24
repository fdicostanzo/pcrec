# widearch3: the text fixes of review r327 and D227 addendum 1

## Summary

docs/design/wide_class_arch.md is now STATUS: DRAFT rev 3. Text only: no build, no compile run, no change outside the note
and this report. main was merged in first; one conflict, in docs/dev/history/claude_md/docs__dev__lanes.md, resolved
by keeping both sides. The code lines newly cited were re-read at T (e7f76c7d2).

## Fixes by id

| id | place changed in the note |
|---|---|
| X1 | condition table, `empty` row; site map S22; design item 2 |
| X2 | condition table, two new rows and the paragraph after it; S13; S20; register row 1/21; design item 7; answers 3 and 4; unit order in answer 4 and "Not remodels" |
| X3 | S6; K-dial and the last bullet of "The way back"; answer 3; design item 6; register row 6c; seams row "ladder to the table" |
| X4 | S14 (class and the four places); "Not remodels" |
| X5 | limits table, row "8 sets, 32 atoms" |
| X6 | RM-1 and RM-2 "Binds" (the nine ids exist at T) |
| X7 | form table row `yields` and the paragraph under it; S5; design item 4 |
| X8 | "The way back", K-form bullet (`raise_any`); RM-2, the unset form; appendix C-23 (31 hits with `raise_any`) |
| X9 | not carried, `which-classes` is answered; the question removed; REQ-OPEN and "Open questions" say so |
| X10 | "Open questions", `hybrid-prefilter` in r327's wording; P-2's event |
| X11 | D103 row; the D227 quote through "only"; answer 4's attribution |
| X12 | noted, nothing changed |

D227 addendum 1: the question, answers 3 to 5, "Requirements read", S8, S10, the form table (`at-max-speed` FOLDS into
the threshold column: its cell at `max-speed` is "none"), K-dial, the T4 table's first two rows, the seams table, design
item 1 (the two cases left to the design). No threshold number is written; the hand counts are quoted as such. No
function gives the byte cost today: the nearest is `pcrec_lower_boxes` (lower_enc.c:472), which returns the byte-range
sequences without building a machine; counting the states of their minimal automaton is new code.

For the manager to check, beyond the listed text:

- **K-dial changed meaning.** With thresholds by position a middle position can also keep today's form for a smaller
  class, so the return to the start is owed at every such position, not only at `--tune=2`. K-dial now reads the column's
  lowest threshold.
- The threshold column is written as a column of `TUNE_TABLE` with `balanced` left as the sentinel (S8).
- r327's answer 4 wording ended "see `which-classes`". That question is gone, so it reads "the owner has not been asked".
  The narrowing (`\p{L}+$` keeps today's form) is not ruled.
- The `hybrid-prefilter` wording predates addendum 1 ("only at the fastest setting"); one sentence under it says so.
- X7's "after `at-max-speed`" became "between `yields` and `preferred`", the same place after the fold.

## Checks run

All rc=0: `make test-spec-history` (11 passed, 0 failed), `make test-plan-lint` (2 passed, 0 failed), `make test-doc-lint` (0 problems),
`make test-claudemd-size` (29 passed).

## State at handoff

Committed on lane/widearch. widearch3_rulings.md had no entry at the last read. Nothing owed, nothing queued.
