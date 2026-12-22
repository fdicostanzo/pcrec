# cloudalert report

## Summary
Two changes on lane/cloudalert: a `cloud-red` line in `scripts/gestalt`, and the cloud `recidentity` kind split from one
shard into five. Premise held: run 50909159985 was failed and `gestalt --owner main` named no cloud run.

## Failed-run line
`scripts/cloud_red` (rules in its header), shown by gestalt; `scripts/gestalt --cloud-ack RUN_ID REASON` acknowledges.
Ack file: `worktrees/.mgr/cloud_ack.tsv`. `unavailable` when gh fails or the helper gives no trailer. Started early and
read later, so gestalt's wall is unchanged (6.1 s before and after, at load ~16).

First real run lists **57 old failures for main, oldest 19 days** (none was ever acknowledged; their branches are still on
origin), and 2 for kit. The line names the 3 newest. To clear the backlog: acknowledge, or `scripts/cloudrun --prune`,
which deletes finished branches and therefore also hides red ones (a consequence of "branch gone = superseded").
Limits: only `cloud/<main|kit|pred>/` (a lane-named owner segment shows to nobody); only the newest 200 runs.
A re-run is recognised as `-b`..`-z`, `-2`..`-9` or `-rN`; `-merged`, `-pins` and similar names are not.

## Identity run
Times from the job logs (run 50940288385 passed; run 50909159985 finished all four arms and hit the 60 min wall during `linkage`):

| unit | passed run | failed run |
|---|---|---|
| default | 11:20 | 14:25 |
| vm | 11:18 | 14:27 |
| noprefilter | 10:11 | 13:00 |
| nocaptures | 10:32 | 13:37 |
| linkage + elision | 4:25 | not finished |

(plus about 20 s of reference builds, which each unit now repeats). Largest 14.5 min against a 60 min wall (limit unchanged).
`run_recursion_identity.sh` had no arm selector, so it gained a dispatch-only `RECURSION_IDENTITY_SHARD=K/N` and
`--list-units` (R-1). R-1: (1) unset adds no output; (2) empty, out-of-range, wrong-N and unit-less selections fail;
(3) both verdict lines of a shard run say `PARTIAL RUN: unit 'X' only, 1 of 5`; (4) no check spans arms (the per-arm
floors sit inside `sweep`; the linkage and elision checks are both in unit `linkage`); (5) `tests/ci/cloud_recid_check.sh`
reads the units from the runner, with planted failures.

Population: every unit still builds the references and splits the whole corpus itself; comparisons are untouched. On run
50940288385 each arm compared 5235 same, 568 control refusals, and linkage 5235 same: the split's verdict must show the
same figures per unit (at this branch's corpus) and `checks passed: 3` in each of the five (15 in all).

Dispatched at d0311afed1e766096f714611123507fc8a53c9c1:
`cloudrun: DONE rc=0 pushed d0311afed -> cloud/main/recidentity/cloudalert owner=main kind=recidentity; verdict arrives as CLOUD-DONE via queuewatch (not waiting)`
`git ls-remote`: `d0311afed1e766096f714611123507fc8a53c9c1	refs/heads/cloud/main/recidentity/cloudalert`

[CLOUD-WALL] is about cloud `make test`; this changes none of its facts, so no status line.

## Checks run
gestalt.test 118/0; cloud_kinds.test 21/0 (includes cloud_recid_check --selftest, 11/0); cloud_gather.test 30/0;
cloud_failures.test 38/0; cloudrun.test 53/0; queuewatch_cloud.test 7/0; `make cloud-check` 17/0; test-plan-lint,
test-doc-lint, test-claudemd-size, test-spec-history rc 0; m6read_check_sab_anchors rc 0. No real unit of the identity
gate was run on this box (the cloud run is it). Whole `make test` not run (by brief).
Summary drift `checkers_lookaround.md` ([UTF8-RATE]) is not from this lane.

## STATE AT HANDOFF
OWED: none
Last rulings applied: R-2. Committed. This lane waits on nothing; the verdict of run `cloud/main/recidentity/cloudalert` goes to main (CLOUD-DONE) and is not yet known.
