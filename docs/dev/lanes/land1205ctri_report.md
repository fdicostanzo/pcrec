# land1205ctri report: cloud mech shard 58 hang

## Premise test
Run 47534748940, job 145719646414 (shard 58/90, 17 rows: S1232 S1244 S127 S1378 S1416 S158 S175 S231 S32 S3251 S333 S3533 S3778 S476 S489 S620 S763). Last log line, then the failure:
`16:33:47Z -- running S763_end_pin_gstart_kept.sh --` (the row start at 17:33:38; the log prints a row only when it STARTS)
`19:33:01Z ##[error]The action 'Run the shard' has timed out after 180 minutes.`
The shard artifact's units.tsv (cloud-shard-58of90) lists 16 finished rows; the one with NO entry is S127 (started 16:34:32). So S763, the last printed, was not the hang: S127 never finished. The 30-minute step limit named in the brief did not stop it: the step ran to the 180-minute job limit (the job log shows only that limit), and nothing inside the driver bounds a row.

## Diagnosis
Reproduced locally under scripts/watchdog: `run_sabotage_matrix.sh S127` reaches tests/lookaround/run_lookaround_diff.sh in the planted tree; one generated matcher (run_arm, line 177 before the fix) sat at 100% CPU for over 2 minutes with empty output until I safekilled the group. Pattern: `(?=(a)|b(?=(a)|b(?=(a)|bc)*+)*+)*+` over the 26-subject cell sweep (1069 cells), default flags, `-p rx --features <FEATS>`. S127 plants `case A_LOOK: return false` in pcrec_nullable (src/opt/mrl.c), which drops the empty-iteration guard above a lookaround; the matcher loops. The batch driver (tests/backrefs/bref_batch.c) carries no step budget, so the loop does not return PCREC_ERR_STEPS as the row's comment predicts. The UNPLANTED product is fine: the unplanted suite is green (below).

## Defect class
A test executes a generated matcher with no per-run bound. Rule broken: D45 / tests/lib/gen_timeout.sh `gen_run` ("every execution of a generated matcher runs under the budget"), and the root situation index row "run something that can hang". A plant that makes a matcher loop then reads as "still running" until the CI job limit (D45's own story). Sibling count by grep (a direct `"$d/t" < cells` / `"$d/drv" <` with no gen_run/timeout): 8 sites in 7 files: tests/lookaround/run_lookaround_diff.sh:177 (fixed here), tests/assertions/run_kreset_diff.sh:395, tests/atomic_groups/run_atomic_diff.sh:395, tests/families/module_diff.sh:76, tests/backrefs/run_dupnames_diff.sh:171, tests/backrefs/run_backref_diff.sh:240,343,386. Others (altcls, counterk, possessify, mrl, rungselect, clspack, recursion) already use gen_run. Class-level fix shape: route every direct matcher run through gen_run, return a RUN-FAIL that the caller scores as a failure. The 7 remaining sites are LISTED, not fixed (scope: the red; no plant is known to loop them; owner call whether to sweep).
Patch-count rule: run_lookaround_diff.sh had 7 commits in 14 days, all feature/section work; this is the first patch of this class.

## Fix
run_lookaround_diff.sh run_arm: `"$d/t" < cells > out` became `gen_run "lookaround run_arm '<pat>'" "$d/t" < cells > out || { echo "RUN-FAIL(rc=$?)"; return 1; }` (sourced gen_timeout.sh already in the file; budget 10 s wall/CPU, 512m). The callers' existing `case *FAIL*` scores it as a failure naming the pattern. Commit d91e1a645.

## Drill
Before: S127 at the previous head: matcher at 100% CPU over 2 min, killed by hand (the hang). After (d91e1a645): `run_sabotage_matrix.sh S127` under watchdog completes: DETECTED, `corpus:222fail/42pass, laround:7fail/6pass`, `== mech run COMPLETE: 1 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0)`, in about 5 minutes. Unplanted: `bash tests/lookaround/run_lookaround_diff.sh` on the worktree build, rc=0, `checks passed: 12, failed: 0` (the 10 s bound does not trip legitimate cells). `make test-codegen`: rc=0 (run_group 22/22 scripts passed).

## STATE AT HANDOFF
Head: the commit containing this report on lane/land1205ctri. Rulings file: empty, no R-n. Owed: the cloud mechrows run over the shard's 17 rows (dispatched, see the message); verdict not awaited. Open for the owner: the 7 sibling sites above.

OWED: none. (Dispatched, verdict not awaited: the cloud mechrows run land1205ctri-rows (cloud/main/mechrows/land1205ctri-rows.*, pushed 163bd4920); verdict arrives as CLOUD-DONE via queuewatch. No local runs owed.)
