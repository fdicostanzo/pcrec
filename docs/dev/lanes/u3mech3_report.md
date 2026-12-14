# u3mech3 report: S1988 (and any last red row) on the lookaround default flip

STATE: complete (S1988); S3061 owed to the manager (see Verdict)

## Rows
| row | before | after |
|---|---|---|
| S1988-lb-range-exhaust-enc-splice | UNDETECTED, zero checks failed (premise reproduced at 2d4ddc913) | DETECTED, encoding 1 fail / 13 pass over baseline 0 (at 4fa20340b) |
| S3061-run-floor-wraps-unclamped (extra, cloud run 49337226092 shard 82) | ANOMALY: g2pres no count scraped | not a flip row; owed (below) |

Cloud run 49337226092 finished (failure). Red rows outside the seven known: only S3061. Rows seen red: S1962 S1971 S1972 S1986 S1988 S484 (known) S3974 S3975 (known, UNREACHED).

## Cause per row
S1988: the plant is in `vm_look_behind_retry` (src/gen/emit_vm.c). After the default flip the witnesses `(?<=a{1,2}|b)x` and `(?<!a{1,2}|b)x` compile to the DFA by default, so DD12a(i) no longer reached the plant's VM block (the planted default route emits no VM block for them). Under `-fno-long-lookaround-dfa` the VM route is emitted again. Stale witness route, not a hole: the default route no longer runs the planted code.
S3061: memfn g2pres arm (tests/mech run of memfn/tests/run_g2_pres.sh). Its run here exceeded 19 minutes (a gnutimeout 3600 wrapper, one arm) with no scraped count; the cloud anomaly reads the same shape (a count never produced). Nothing in it touches lookarounds, so the flip is not implicated by anything I found, but I did not see its verdict.

## Verdict
S1988: stale check side, fixed. S3061: unconfirmed, not attributed to the flip; no re-aim, no edit. Needs a manager rerun/look (rerun alone: `bash tests/mech/run_sabotage_matrix.sh S3061`, expect it long).

## Fixes
tests/codegen/run_encoding_checks.sh: `compile_pair` takes a `DENY_TAG` pattern prefix that adds `-fno-long-lookaround-dfa` to both encodings' compiles; the two varying-lookbehind witnesses are now ALSO compiled under the deny (the default arms stay). Check-only; no src/cli/lib edit (I attempted a hand plant in src/ to inspect, it was refused, and I did not retry; the matrix plants in its own scratch tree).

## Defect class
Witness-route drift: a check's witness stops reaching its plant's site when a default changes (learnings 3, [MECH-REACH]). Sibling count: the seven rows of u3mech/u3mech2 plus S1988 and (unknown) S3061.

## Checks run
- `bash tests/mech/run_sabotage_matrix.sh S1988` before: UNDETECTED; after the commit (the matrix plants from the committed SHA, not the working tree): DETECTED.
- `make -C <worktree> test-encoding-checks`: checks passed 14, failed 0.
- S3061 run alone: killed by me (safekill) after about 20 min, no verdict.

## Owed runs
none owed by the brief; S3061 verdict is the manager's to rerun.

## STATE AT HANDOFF
Rulings file u3mech3_rulings.md was empty at every check; last R-n applied: none. Branch lane/u3mech3, WIP commit 4fa20340b plus the report commit.
OWED: none (S3061 verdict is the manager's rerun, not an owed run of this lane)
