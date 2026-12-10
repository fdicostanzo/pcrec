# u2e2b4fix report (lane u2e2b4fix, sonnet, 2026-12-05): r173 Manager rulings 2 and 3 on step (b)

## Premise test
On the unmodified branch (2d45d1396 + nothing), `run_product_emit.sh` with plant V4IX: checks passed 14, failed 0 (green; 635 wrong cells exist only under `-fno-premul-table`, which no block compiled). Plant V3RB: green (14/0). Unplanted: green. Both reproduce the coordinator's claim. V1DT was red on the old suite only through 2 .rxt cells of out-of-bounds luck (102 passed, 2 failed).

## Fixes
- CHECKS-2 (S4170, plant V1DT): new RESOLVE section in tests/lookaround/run_product_emit.sh: cells compiled under the levers, run through `_search` under ASan+UBSan, libpcre2 spans, per-cell REACH text. Cells `xabc` from 1 and `aaabc` from 2 were found by brute force (36 of 7,736 cells trip the sanitizer under V1DT). Plant V1DT now reports `art.c:90:21 runtime error: load of address` on those cells (sanitizer, not layout luck).
- CHECKS-5 + MEMORY-1 (S4171, plant V3RB): text pin `reverse_resolve_floor = search_from > 2 ? search_from - 2 : 0;` on `(?<=ab)c+` and the by-class block (red under V3RB). The unreachable `-1` arm is gone: `dfa_resolve_before` now `pcrec_ctx_fail`s on a negative reach and `emit_resolve_floors` has one spelling (emitted bytes unchanged: the arm never appeared in any artifact).
- CHECKS-6 (S4172, plant V4IX): RESOLVE cells compiled with `-fno-premul-table` (`abc` from 2, `aabc` from 2, `xabc` from 3), REACH `RX_DFA_TABLE "indexed"`. V4IX is red on 3 cells.
- ANSWERS-1 + CHECKS-1: product_resolve.gen.py/.rxt gain the floor>0 view cells `xab`/`aab` from 3, `abab` from 4 (libpcre2: 3 3, 3 3, 4 4), regenerated with tests/lib/p2gen.py (104 cases). S4131 plant: 4 failed .rxt cells where it had 1. S4131's Detector line names them.
- CHECKS-4: S74's header names `\B\w+\B` on "xfoo foo" from 2; SAB_REACH `grep -c 'search_from ? rx_reverse_accepts_class'` = 1 clean, 0 under the plant.
- CHECKS-7: S4132 swaps SAB_REACH_POP for a text SAB_REACH (clean artifact lacks `scan_run_length < 3ULL`, plant has it: 0 vs 1).
- Rows S4170-S4172 take sabotage ids from my S4170-S4189 range.

## Docs
- checkers.md: both positive-lookbehind cells moved from (d)'s list to (b)'s (3a); u8 EDGE plant witness flagged as an OBLIGATION for (d) (the cell is answered by (b) with no edge table); TWIN-1 (BASE's seed mark was inert: (8) fires only under `prefilter_reseeds`, reverse machines have none); a nets paragraph (S4170-S4172, the refused `-1`, CHECKS-3's unwitnessed floor-context read with the question sent to (d)); STRUCTURE-1 (the chain-value row KEEPS the store, names the default `tagged` site `(\s+)$`, counts `tagged`, value half UNWITNESSED with trigger).
- src/opt/scanedge.c: the deletion argument lists FIVE writers (entry seed, step, reseed, view select, twin switch) each with its answer; header "THE PRECONDITIONS (1)-(8)"; (6)'s block names the twin switch (comments only).
- product_resolve.gen.py/.rxt comment: the bound accept's floor-context read is NOT witnessed (CHECKS-3, DOC only).
- plan.md: [CHAIN-VALUE-DEL] (backlog; rides the next default abi event). tests/lookaround/CLAUDE.md updated. plan_lint 0 violations.

## Gates
- `make strict` rc 0; `m6read_check_sab_anchors.py`: 1645 rows, all anchors resolve; `run_product_emit.sh` unplanted 15 passed, 0 failed.
- Plant drills (red on plant, green unplanted): V1DT red (sanitizer cells + 2 .rxt), V3RB red (5), V4IX red (3), S4131 red (4 cells), S4132/S74 REACH separates (1/0). REACH commands of S4170-S4172, S4132, S74 print their expected text on the clean tree.
- The matrix itself (REACH_ONLY included) yielded to the box lock (queue job 380 holds it), so it is owed. test-codegen/lookaround/core/memfn-arch/compound ride the owed `make test`.
- Default bytes: no default emitted path changed (the removed arm never appeared); the sweep job confirms against 2d45d1396.

## STATE AT HANDOFF
- Branch lane/u2e2b4fix, worktree /home/pcrec/projects/pcrec/worktrees/u2e2b4fix, all committed. Last ruling applied: none (rulings file empty; r173 Manager rulings 2 and 3 applied).
- OWED (queued via boxqueue, scripts in /var/tmp/pcrec-pcrec/scratch/u2e2b4fix/jobs/, dry-run clean): `390-u2e2b4fix-test` (make test, perfrun), `391-u2e2b4fix-mech` (S4170-S4172, S4130-S4132, S74, S4086, S4090, S4120, S4003, S4093, then REACH_ONLY on the 95-row list + new rows), `392-u2e2b4fix-sweep` (emit_sweep.py + both populations vs 2d45d1396 built in scratch base/; expect 0 movers).
- Not done / for others: TWIN-4/TWIN-3/TWIN-5 and STRUCTURE-2 PLANs are ruling 4/5's, not this lane's.
