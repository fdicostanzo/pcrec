# landu4: landing branch for [FLIP-LOSSES] unit 4 (the lookbehind filter)

## Summary

`lane/landu4` = main fffd361d3 + `git merge --no-ff lane/u4merge` (bdb3c77eb) = **e6b866f10**, then
48c4d434b (ledger sha, timing verdict, plan status) and the commit carrying this report. abi 116 -> 117. No
product code was written here. Main was neither touched nor pushed. Take the branch by merge or fast-forward,
never a squash: the identity pins name faca4d8bb, which the branch contains.

Premise test: `git diff lane/u4merge HEAD -- src memfn/src lib cli` has the same hunks as
`git diff 617c0c606 fffd361d3` over the same paths (src/core/internal.h, src/core/limits.def,
src/gen/lmwalk.c: lane/lmspine), so the merged product is unit 4 plus what main changed.

## Conflicts and how each was resolved

| file | resolution |
|---|---|
| docs/dev/full_suite_ledger.md | main's recount kept whole; unit 4's line placed after the lmspine line |
| docs/dev/history/claude_md/docs__dev__lanes.md | append-only: both sides' lines |
| docs/summary/checkers_lookaround.md | only the `verified:` line conflicted; the merged text was 77 bytes over the cap, wording trimmed; re-verified, as search_kit.md |
| tests/ci/cloud_mech_shards.tsv | regenerated, `tests/ci/cloud_reweight.sh mech`: 1815 rows = 1815 sabotage ids |
| tests/rxtsource/run_rxtsource_tests.sh | `scripts/regen_pins.py`: 365 files / 8129 blocks / 120583 lines; run.sh 8124 / 120566; C3 42006 of 45507 |
| tests/startset/manifests/manifest_s2_vm_forced.tsv | both sides' rows; the generator then found 0 gained, 0 lost (5178 corpus rows) |
| tests/memfn/d3_census.tsv, d3_floor.tsv | regenerated: census 90 / 272 / 135 / 348; main's hand notes kept, re-read, unit 4's movement added (every gained member is a pattern of landctx_answers.rxt) |

regen_pins: `lost=0, problems=0`. tests/codegen/run_recursion_identity.sh merged without a conflict: its diff
against main is exactly unit 4's diff (FILEPIN and ABASEPIN faca4d8bb), and main's five units are intact
(`--list-units`; `cloud_recid_check.sh recidentity`: 5 units, one shard each). The earlier pins 617861ab6 and
81a92265d are ancestors too.

Timing (re-run 2026-12-22, `/var/tmp/pcrec-pcrec/scratch/u4verdict/retime/verdict.txt`): V2, the only scalar losses
being the accepted `(?<=é)x` utf8 one (D212 add. 6). `lookflip/reach-dense` is steadily about 4 % slower on dense
text (medians recomputed from rep.tsv: 1.039 dense, 1.040 lit, 1.043 dense in 512-byte chunks), inside the 4.4 % limit.

## Checks run

All on 48c4d434b's tree, local, rc 0 (logs `/var/tmp/pcrec-pcrec/scratch/landu4/`): `make strict`; test-codegen (23/23
scripts); test-registry; test-rxtsource; test-startset; test-memfn-d3floor, test-memfn-simdfloor, test-memfn-deleg;
test-doc-lint, test-plan-lint, test-spec-history, test-cloud-population, test-claudemd-size. The reach-arm,
sabotage-anchor and start-reader checks were clean on the merge before it was committed. Not run locally: the full
`make test` and the identity gate (the cloud runs below).

## STATE AT HANDOFF

- Rulings file landu4_rulings.md: last entry R-1 (PROCS=4 on every suite make), read after the last local suite had
  ended, so no suite ran under it. The suites were pinned to 4 CPUs (`taskset`) but started nproc workers: the load of 41.
- `summary_lint.py --drift`: one line left, pred_mapping.md on docs/dev/pred/from_main.md (main's M-25 to M-27),
  not caused by this landing.
- lanecheck ends rc=1, not 0: the DELIVER file's `owed:` line is a sentence ("cloud runs, by name and commit"), and
  lanecheck reads each word as a box-queue key. Those are its only issues. The file is the manager's and was not edited.
- Manager owes: read the two cloud verdicts, then merge to main and start the full cloud suite on it.

OWED: cloud runs on 5a6ca517f (only this report and the rulings file changed after it): `cloud/main/test/landu4` (make test) and
`cloud/main/recidentity/landu4` (five shards). No verdict read.
