# u3bafix report: review r205 rulings applied to U3 step 3d-A (lane/u3ba)

## Summary

Review r205's FIX-NOW and DOC items are applied on lane/u3ba and committed. The design of record (checkers.md REVISION 12.2, lane/u3fixd3) is merged in. `make strict`, `test-plan-lint`, `test-claudemd-size`, `test-core`, `test-memfn-forms`, `test-memfn-manifest` and `run_product_emit.sh` are green; the full `make test` is QUEUED, not run (owed below). No answer moved: the code changes are a table walker, a record and a check.

## Design merge

`git merge --no-ff lane/u3fixd3` (83753a2b1): one conflict, the one-line entries for u3ba_report and the u3fixd reports in docs/dev/history/claude_md/docs__dev__lanes.md; both sides kept.

## Fixes by finding

- R-1: tests/memfn/c12_ceilings.tsv header and row name each loop's direction (forward priming a reverse skip, reverse priming a forward skip) and cite R-51 amendment 1; the PRIMESYNC row in site_manifest.tsv cites R-51 amendment 1. `test-memfn-forms` and `test-memfn-manifest` green.
- R-2: S4092's SAB_REACH now asserts the red witness `a+(?=baz)` (`prime=sync` on priming-reverse, the `rx_prime_rev(...match_end_position)` call, the `high` bound with 3). RED shown by changing the witness to `a+(?=ba)` (`REACH_ONLY=1 run_sabotage_matrix.sh S4092`: `reach:MISSING(1/2)`, rc 1), GREEN restored (`reach:ok(2/2)`).
- R-3: run_product_emit.sh gains a SHAPES table (6 rows: sync, fold, walk x forward, reverse; no extra witnesses beyond product_walk.rxt's patterns) that greps the emitted `<prefix>_prime_<side>` text, plus a row-count pin. RED shown by making `prime_sync_applies` and `prime_fold_applies` return false (4 FAIL lines, the 2 walk rows stay green), GREEN after.
- R-4 (pin): tests/core/product_check.c requires `prem_tables >= PREMISE_TABLES_MIN` (65, measured) and `prem_skip == 0`. RED shown at a floor of 66, GREEN at 65 (`make test-core`).
- R-6: `prime_walk_rows[]` is walked by `PCREC_FIRST_ROW`, with a `shape` column, a `_Static_assert` on the row count, no `prime_walk_always`, `PcrecPrimeWalk` declared above `PcrecPrime` and `walk` typed as it, the five casts dropped. Same answers (run_product_emit and test-core green).
- R-7 (comment): the cost comment names PCREC_MAX_LOOKAROUND_DFA_CELLS / `look_cells_charge`.
- R-13(c): `Ctx.prime_walk_emitted[2]` is set by `prime_pool_emit` when it emits a side's walk; `seed_emit_primed` fails with pcrec's internal error when it calls a walk that record does not show. A first version re-asked `prime_machine_walked` (the predicate that decided the emission) and could not fail on a divergence; the record version does. RED shown by planting `if (1 || ...)` in the walk-emission loop (internal error), GREEN after.
- R-13 headers: `prime_walk_always` gone, `prime_sync_applies` and the table headers reworded, the orphaned `prime_pool_emit` header moved onto it.
- R-9 (code side): dfamemo.c's trace comment and product_walk.rxt's header say REACH = `prime=` + the side's walk call.

## Design (checkers.md) and records

- R-5, R-7 (design line), R-8, R-9, and R-4's wording are edited in 3d-A (the minimization ground replaced by the per-component argument with the unlock named, the third `_sync[256]` table in the walk bullet and the cost line, the REACH sentence, the pin and the manual-tool wording).
- 3d-A OPEN ITEMS block (before 3d-B) names R-4's corpus-pass runner, R-11, R-12 and the R-51 amendment, each PLAN, none built.
- R-10: a correction line is appended to docs/dev/lanes/u3ba_report.md (x0.52 -> x0.88 cycles, x0.68 instructions). checkers.md itself already says x0.87. owner.md and the journal are the manager's (untracked or main), not touched.

## K entry

K185 in docs/dev/known_issues.md (this branch has no K182; K183/K184 are on lane/u3bc, so a merge needs the entries ordered by hand): the `-O2 -Wall -Wextra -Werror` array-bounds failure, reproduced here for `(?<=ab)c+`, `(?<=(?s).{3})x` and `(?<![a-z]{2})cat` (clean at -O1 and in the default arm); D203 class (the dead-sentinel discipline), sibling count by grep (11 `_accepts(` lines in emit_dfa.c; only the seeded-entry read is flagged), and "U3 step 4 does not flip while open". The step-4 preconditions line is added to checkers.md directly above "Step 4. THE FLIP". The 15-of-225 count is the review's; this lane reproduced three members, not the 15.

## STATE AT HANDOFF

- Branch lane/u3ba; the tip is the commit carrying this report (see `git log`). Rulings file u3bafix_rulings.md was empty at every re-read.
- OWED: `200-main-u3bafix-test` (full make test, not-before 07:45, patience 36000 s, cap 9000 s, so it cannot reach the 20:00-01:00 hold). Its verdict is the make `*** [test-X] Error` lines in its log. No pin regeneration was run: the edits to product_walk.rxt are comment-only, so a read of that job's rxtsource/startset/d3 sections tells whether a pin moved.
- Not done by this lane: the cloud shard table and pin regeneration for the landing (r205 landing note 3); R-10's owner.md/journal edit.

- Queue key note: the job NAME is `200-main-u3bafix-test`; the queue KEY (what `boxqueue state` takes) is `main-u3bafix-test` (state: pending, gated to 07:45). `scripts/lanecheck u3bafix` reports DONE rc=1 on exactly that one issue ("owed job 200-main-u3bafix-test is not in the box queue"): the deliver file (manager-written, not edited here) spells the name, not the key.
