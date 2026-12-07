# Lane guards report (2026-12-07, sonnet)

## Summary
Two guards for defect classes that reached the cloud full suite on 2026-12-06 because no landing ran the catching check.
(1) `make test-cloud-population`, a new TEST_SECTIONS member (~6 s wall, needs build/pcrec, which `all` provides): a lane that adds a sabotage plant, an axes job or a san script without regenerating the cloud tables now goes red at its own `make test`. (2) One sentence in BOILERPLATE.md making a lane that adds or edits `.rxt` files run the forced `--engine=dfa` axes sweep on those files.

## Changes
- `tests/ci/cloud_population.sh` (new): for kinds mech, axes, ubsan, asan, runs the `population` command from tests/ci/cloud_kinds.tsv (the same commands `cloud-check` check 1 runs, so one source) and on a red prints the check's own DROPPED/EXTRA/DUPLICATED lines plus `FIX: make cloud-reweight KIND=<kind>`. The `test` kind's check is already `test-ci-shards`; workflow-permission and other `cloud-check` checks stay opt-in.
- `Makefile`: target `test-cloud-population` (prereq `all`, writes the trailer `.ran`), added to TEST_SECTIONS and `.PHONY`.
- `tests/ci/cloud_test_shards.tsv`: row for the new section in shard 3 (weight 10, ESTIMATE; no CI measurement yet). `make test-ci-shards`: 18 checks pass. TT-9 does not apply (the script is not named `run_*.sh`).
- `docs/dev/lanes/BOILERPLATE.md`: appended to the `.rxt` rule: run `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh <files>` and expect zero `UNDOCUMENTED refusal` lines. Spelling verified on two files (tests/altcls/altcls.rxt, altnf_lookbehind.rxt): 5.8 s, 0 UNDOCUMENTED lines. It also prints `AXIS FAIL ... refused_documented ... BELOW its K35 floor` for the vm axis on a file subset; that is the subset, not a defect, and the sentence says so.
- `tests/ci/CLAUDE.md`: file entry; lanes history index line added.

## Plants
In the worktree, edit, run `make test-cloud-population`, `git checkout` the file:
- dropped mech row S1968 from cloud_mech_shards.tsv: `FAIL: kind mech ... DROPPED (in no shard): S1968`, FIX line, make Error 1; the other three kinds PASS.
- dropped axes row `--analysis=fire-c2a` from cloud_axes_shards.tsv: `FAIL: kind axes ... DROPPED (in no shard): plan-job --analysis=fire-c2a ...`, FIX line, Error 1.
- restored: all four PASS, "cloud population: all kinds hold their populations" (mech 90 shards/1671 ids, axes 20 shards/127 jobs, san 4 shards/45 scripts).

## Runs
- premise: build under boxlock rc=0; `make test-cloud-population` green (6.2 s); `make test-ci-shards` (18 checks), `test-claudemd-size`, `test-doc-lint` green.
- OWED: branch `make test` queued via boxqueue batch (perfrun), key `200-guards-b202612070158251158340.test`; verdict not read. Expect: no `*** [..test-` lines; test-cloud-population and test-ci-shards in the trailer.
- Not done: a CI measurement for the section's weight (ESTIMATE); `make cloud-check` itself not rerun after the change (its check 1 is unchanged and its test-kind population includes the new row via test-ci-shards).

## STATE AT HANDOFF
Commits on lane/guards (code commit 56c652253 plus the report commit). Last ruling applied: none (guards_rulings.md empty). Owed: queue key above.
