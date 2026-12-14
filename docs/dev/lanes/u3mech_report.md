# u3mech report -- mech rows red on the lookaround default flip (8fd12a95b)

## Rows
Cloud run 49337226092 (still in progress at the last check: 5 failed shards of 90, all five read; shards 22, 38, 39, 50, 51).

| row | red state | class | evidence | fixed |
|---|---|---|---|---|
| S1971-lb-sentinel-skips-restore | UNDETECTED, 0 checks failed | (a) STALE | witness file `lookbehind_variable_witness.rxt` hosted on the DFA by default; the plant is in the VM loop (emit_vm.c). Reproduced locally; DETECTED under `-fno-long-lookaround-dfa` | y |
| S1962-lb-range-negative-internal | UNDETECTED | (a) STALE | same witness file, same cause | y |
| S1972-lb-trail-term-short | UNDETECTED | (a) STALE | same | y |
| S3974-rxt-lever-gate-walk-arms-only | UNREACHED (pop 8, floor 9) | (a) STALE | `k172row` cells in tests/compound/run_shell_checks.sh fell 9 -> 8 when 341a75586 retired the `--harness=product` row | y |
| S3975-rxt-lever-gate-two-levers | UNREACHED (pop 8, floor 9) | (a) STALE | same pop floor | y |

## Cause per row
S1971/S1962/S1972: the flip makes the lookbehind default route the DFA, so the VM varying-branch loop the plants mutate is not on the default route of the witness file. The old behaviour is the deny's program. S3974/S3975: a population floor pinned the count before the retired lever's row was removed; the sabotaged site (`harness_any` in cli/main.c) is live and still detected.

## Verdict
All five are (a); no (b) hole found. Five rows, under the 6-row stop, so all fixed.

## Fixes
- tests/mech/run_sabotage_matrix.sh: new per-row field `SAB_HARNESS_RXTFLAGS` (passed as `RXTFLAGS` to the harness arm only; documented in the usage text, reset per row). No existing row changes behaviour.
- S1971, S1962, S1972: `SAB_HARNESS_RXTFLAGS="-fno-long-lookaround-dfa"` (re-aim at the deny, r232 general form step 3).
- S3974, S3975: `SAB_REACH_POP` floor 9 -> 8 (the count is real: 8 cells).
- No row added or retired, so no cloud-reweight / population change.

## Defect class
Not a defect: stale witness routing. Sibling note for the manager: 24 more rows use the same witness file (`grep -l 'SAB_HARNESS_TARGET=.tests/lookaround/lookbehind_variable_witness' tests/mech/sabotages`); they were not red in the cloud (or their shards were pending), so they are detected through other cells. They plant the same VM site and would be stronger with the same RXTFLAGS; left alone under the stop rule's spirit, say if you want them swept.

## Checks run
- S1971, S3974 reproduced red on the build (rc=1), then S1971, S3974 rc=0 after the fix; S1962, S1972, S3975 rc=0 together (DETECTED/REACHED, unexpected 0).
- REACH_ONLY=1 over the 413 rows whose definition mentions a lookaround: reached=287 unreached=0 declared-unreached=5 now-reached=0 no-probe=121 (no-probe rows are harness-target rows; only a real run sees them, hence the 24-row note above).

## Owed runs
none (the manager reruns cloud mech).

## STATE AT HANDOFF
Last ruling applied: R-1. Branch lane/u3mech; all edits committed.
OWED: none
