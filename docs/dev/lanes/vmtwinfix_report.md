# vmtwinfix: review r450's fixes to the VM re-run (K289)

2026-12-31, sonnet. Branch lane/vmtwin. Tests, scripts and documents only; nothing under src/, cli/, lib/ or memfn/src/ is touched by this lane's own commits.

## Summary

- All the review's fix-now items are done: every re-run block now also runs with its prefilter, two counts are checked in a band, and the matrix's corpus arm is one run.
- The ten blocks that had lost their prefilter run have it back; no wrong answer of pcrec was seen.
- The whole corpus: 137,421 cases and 16,384 re-run checks, 0 failures, in 12 min 18 s.
- Each new planted bug is seen.
- lane/mechtrim (a5f7c4b12) is merged into the branch, as ruled (R-BB).

## Fixes by finding

Commit b00e9d3cd unless said. F-numbers are review r450's.

| finding | what was done |
|---|---|
| F1 | `vm_rerun` runs the third run (`--engine=vm -fprefilter`) on every block it runs again |
| F2 | `run_size_log.sh`: the third runs equal the blocks run again |
| F3 | `vm_rerun_check.sh`: a compiler whose default artifact says an unknown VM search word; row S6087 on the equation |
| F4, F5 small | two counts, each from a floor to 150 above it: blocks the VM answers (floor 3,850) and blocks it answers with no prefilter in front (floor 2,590). The run line gained `unfiltered=`. Above a band the message names the variable and the value (the count less 40) |
| F5 full, F8 | PLAN, a sentence on [TEST-REVIEW] |
| F6 | the matrix's `harness` arm is one run with `RXTVM=1`. The wait for another row's clean run (arm bound plus 600 s) fits one run, so it is unchanged |
| F7 | the check reads that arm for `RXTVM=1`; row S6089 |
| F9 | nothing to do beyond the regenerated shard table |
| record | docs/dev/reviews/2026-12-31-r450-vmtwin-code.md and its directory, INDEX, SC-45, CHECK-44, docs/dev/guide/critics.md (bb8747090) |

Two existing rows were re-aimed: S6062 (the floor comparison is now one function) and S6067, which plants F1's own fault (the third run only where the default artifact is a hybrid).

## Counts

Whole corpus on the dev box, `make test-corpus` at 3a151396f, `PROCS=6`, without the box lock (R-BB), beside another lane's `make test`:

| count | value | floor | top of band |
|---|---|---|---|
| blocks | 8,979 | | |
| run again | 687 | | |
| third runs (`hybrid=`) | 687 (was 601) | equals "run again" | |
| on the VM already | 3,203 | | |
| DFA without groups | 5,089 | | |
| the VM answers | 3,890 | 3,850 | 4,000 |
| with no prefilter in front | 2,630 | 2,590 | 2,740 |

Wall time 21:51:07 to 22:03:25 (the size log's own stamp). It is not comparable with the earlier 11 min 57 s, which was taken under the lock.

## Planted bugs

Real matrix runner at b00e9d3cd (12 rows, 0 unexpected, 0 anomalies). The check's split claim was divided in two after that run, so S6067's message is its second half.

| row | verdict | by |
|---|---|---|
| S6060 | DETECTED | vmrerun 18 fail |
| S6062 | DETECTED | the two floor checks |
| S6066 | DETECTED | vmrerun 13 fail |
| S6067 | DETECTED | the third-run claim on the three-block file |
| S6086 | DETECTED | the two "above their band" checks |
| S6087 | DETECTED | the population equation's check |
| S6088 | DETECTED | the third-run count's check |
| S6089 | DETECTED | the matrix arm's check |
| S140, S304, S5061 | DETECTED | the corpus arm |
| S160 | UNDETECTED, as declared | 2,296 corpus cases pass |

## Tests

- `make test-corpus test-codegen test-ci-shards` at 3a151396f: exit 0, no `***` line; the size tripwire green.
- `vm_rerun_check.sh` on the merged tree: 27 passed, 0 failed.
- `test-doc-lint`, `test-spec-history`, `test-plan-lint`, `test-claudemd-size`, `test-cloud-population`: exit 0 (re-run after this report's commit, see the handback).
- `m6read_check_sab_anchors.py` green; `cloud_mech_check.sh`: 120 shards hold 2,675 ids.
- `make test-rxtsource` whole was not run on the box; the cloud `test` run holds it.
- NOT run after the mechtrim merge: any row through the matrix runner. A local run of six was stopped under R-CC; the cloud `mechrows` run holds them.

## For the landing

- lane/mechtrim a5f7c4b12 is already in the branch. The `harness)` arm merged by itself into the wanted union: its target list, one run with `RXTVM=1`, its "no case ran: unmeasured" line.
- Conflicts solved: SC-45 holds both lanes' sentences; docs/summary/testing.md re-stamped; the shard table regenerated (`make cloud-reweight KIND=mech`; 2,675 ids, each once).
- If mechtrim moves again, S6089 needs the text `PROCS="$INNER_PROCS" RXTVM=1 \` once in the matrix runner.
- mechtrim may narrow S1175 to `tests/assertions` once this has landed (its target is still `tests/revend/stage2_captures.rxt`).
- docs/summary/search_kit.md reads drifted from main's own memfn/docs/requests.md, not from this lane.

## STATE AT HANDOFF

Done. Last ruling applied: R-CC. Nothing owed on the box. Dispatched from the final commit and not waited for: one cloud `test` run and one `mechrows` run (S6060 to S6067, S6086 to S6089, S168, S160, S1175 and the thirteen rows); the `git ls-remote` lines are in the handback message. No borrowed copy is held.

OWED: none
