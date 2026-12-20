# flipref2x report: r247 fixes on lane/flipref2 (unit 2c)

Branch lane/flipref2x, cut from lane/flipref2 0a19bf20d. Code commit b4313959e. Rulings file: empty, none applied.

## Fixes

PREMISE TEST: on 0a19bf20d the old S4620 plant deletes the `pcrec_dfa_seed_iter` call (its SAB_AFTER is `PcrecSeedIter it = { .k = -1, .rows = 1 };`), and the `unanch_start` row of tests/core/start_readers.tsv counts `+pcrec_dfa_seed_iter` (calls 0 then), so the review's claim holds by reading the plant text and the census row; I did not build the old plant.

- CHECKS-1+3 (tests/mech/sabotages/S4620_seedit_unanch_rows.sh): the plant keeps the constructor and clamps `it.rows = 1` in the init expression (`*sab_it = (it.rows = 1, &it)`); header corrected (bytes move, no answer moves); byte witness added as two `none|...` rows in the STAMPS table of tests/lookaround/run_product_emit.sh (`(?<=c|zca)a*`, `(?<=a|bc)d*`); SAB_SUITES `prodemit`, SAB_EXPECT DETECTED; REACH and POP moved to the corpus pattern `(?<=c|zca)a*` (product_value.rxt). Matrix read: `prodemit:3fail/34pass DETECTED` (log `$PCREC_TMPDIR/scratch/flipref2x/mech.log`).
- CHECKS-4: `pcrec_dfa_seed_iter(d)` lost its bool; new `pcrec_dfa_seed_iter_g(d)` (src/ir/dfa.c, src/core/internal.h) builds the `\G`-including iteration. precondition (8) in emit_dfa.c calls it; the `dfa_form_derive` row of start_readers.tsv now counts `+pcrec_dfa_seed_iter_g`. `start_readers_check.py` green.
- CHECKS-2 (S4622): REACH greps `^ *rx_forward_scan_edge:;`; header says the witness's s1g cells are s0 and no `\G` compile on the DFA route enters (8). With CHECKS-4 the row is DETECTED by `core` (SAB_SUITES core, SAB_EXPECT DETECTED), the plant calling `pcrec_dfa_seed_iter` in place of `_g`.
- DOC: CHECKS-5 (internal.h: order is diagnostic only, bound by no check), GENFORM-1 (cursor contract: same `d`, do not touch `k`/`rows`/`with_g`), GENFORM-2 (emit_dfa.c "every row asked" comment and precondition (8)'s comment now name the iterator and the order claim).
- Not touched: docs/design/dfa_engine/flipcand_design.md.

## Byte identity

REF lane/flipref2 0a19bf20d, subject b4313959e, `scripts/emit_sweep.py --no-self-check --jobs 4` under the box lock; logs in `$PCREC_TMPDIR/scratch/flipref2x/sweep-*.log`.

| arm | result |
|---|---|
| base (--features all, corpus 8,089 argv keys, all streams) | `emit_sweep: DONE rc=0`, 11 stream lines, every one movers=0 asymmetric=0 |
| --extra='-e utf8' --no-differ-floor | `emit_sweep: DONE rc=0`, 11 stream lines, every one movers=0 asymmetric=0 |
| --trace | `emit_sweep: DONE rc=0`, 11 stream lines, every one movers=0 asymmetric=0, trace: CLEAN |

## Checks run

- `make strict`: clean. `python3 -I tests/core/start_readers_check.py`: all PASS. `scripts/m6read_check_sab_anchors.py`: 1757 sabotages, all anchors resolve, rc 0. `bash tests/ci/cloud_population.sh`: all kinds hold their populations. `python3 scripts/check_sab_reach_arms.py --selftest`: green.
- `make test-codegen`: run_group 23/23 scripts passed.
- `bash tests/mech/run_sabotage_matrix.sh S4620 S4622` on b4313959e: both DETECTED, 0 anomalies. REACH_ONLY on S4620-S4622: all REACHED.
- Owed: the full `make test` and the mech rows S4620 S4621 S4622 (queued, below).

## STATE AT HANDOFF

Last ruling applied: none (rulings file empty). Owed queue keys (batch b202612181644534052719, chained, snapshot of b4313959e): `300-flipref2x-b202612181644534052719.build`, `301-flipref2x-b202612181644534052719.test`, `302-flipref2x-b202612181644534052719.mech`. The test job's start depends on the queue; if it is still running at 19:50 the owner's window begins (the batch has no not-before gate).
