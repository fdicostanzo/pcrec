# Testing: what runs where
verified: 5132b7e7f8c926e04d4bf70cedc99baef5df5eb1 2027-01-01

**The full suite runs in the CLOUD. Never ask the owner for a box window for it** (his reminders: 2026-12-14 "Why not
run in cloud?", 2026-12-25). One command: `scripts/cloudrun --suite --owner main --ref main`. When D177's triggers fire
(docs/dev/full_suite_ledger.md), the manager sends it without asking and tells him the result.

**The cloud suite's seven kinds** (tests/ci/cloud_kinds.tsv), start to verdict with the wait for machines, median (longest):
test 48 min (6.6 h), axes 3.3 h, ubsan 49 min (3.5 h), asan 72 min (5.2 h), recidentity 26 min (3.2 h), growth 42 min to
3.8 h (two runs), mech (every planted bug, 120 shards) 12 to 15 h (two runs). Several suites at once wait for the same machines.
- One kind: `scripts/cloudrun --owner O --kind K`; named planted bugs only: `--kind mechrows --rows S1,S2` (30 at most).
- State: `--status`; verdicts arrive by `scripts/monread main`; nobody polls. Send it in the background: each kind's push
  runs the pre-push checks, so seven kinds take several minutes.

**What stays on the box**

| what | how | needs his yes |
|---|---|---|
| timing, bench | a queue job with `timing` in its label | yes, a window (never 20:00-01:00) |
| out-of-memory and static checks (alloc, lint) | docs/dev/lanes/alloclint_job, minutes | no, by day |
| `make test` before a landing | `scripts/boxqueue`, about an hour | no, by day |
| one section or one planted bug | `make test-NAME`; tests/mech/run_sabotage_matrix.sh ID | no |

**CI** runs `make`, strict and `make test` on every push to main (.github/workflows/ci.yml); a push cancels the run in
progress, so read CI first, push second.

**Reading a verdict**: make's `*** [...] Error` lines, never a count of sections. A failed upload is INFRA, not RED.

**Fallback only**: the whole battery on the box, `scripts/fullsuite_job.sh`, 12 to 13 hours.

**Due**: fixed-place groups are on by default since a338a8632 (major); the whole suite goes out at tonight's tip (2027-01-01).

**The VM stays tested** (K289): `make test-corpus` answers each pattern with groups whose search the DFA runs again under `--engine=vm`
(`RXTVM=1`). 116 slow planted-bug rows run only the part of their suite that catches them, listed in the row.

**Known now (2026-12-25)**: tests/codegen/run_landmark_walk.sh section 3 counts the blocks a search enters, not
time, so a busy machine cannot turn it red.

**Lane housekeeping**: a lane ends on `scripts/lanecheck`, which puts away its own items over 100 MB (D256);
`scripts/scratchprune` takes finished scratch (D226), `scripts/borrowtree` lends source copies (D230).

Depth: docs/testing.md; box rules and templates docs/dev/lanes/RUNS.md; the skill `pcrec-test`; planted bugs D69.
