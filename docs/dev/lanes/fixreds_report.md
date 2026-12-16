# fixreds report

## Summary
Both cloud reds reproduced at 784bafb08 and are fixed in one commit (2e81ad90c). Neither was a stale plant or a new unrooted temp site in the lane's own code: (A) the checker's arm reader, (B) one new python temp site.

## Shard 5 SABANCHOR
Premise: reproduced, 34 BAD RUNNER PLANTS, all `TWIN DETECTOR MOVED` for memfn/tests/run_g2_pres.sh (the mech half's 1718 rows were fine). Cause: s3061fix changed the g2pres/g2pres-asan arms in tests/mech/run_sabotage_matrix.sh to score through the new `score_g2pres`. scripts/m6read_check_sab_anchors.py `arm_runners()` only counted an arm block that contains `score_arm `, so both arms vanished from its arm table and no row's SAB_SUITES ran the runner. No plant_spec text moved, so no plant was re-aimed (nothing weakened). Fix: the arm reader accepts `score_arm` or `score_g2pres` (non-comment line). Result: green, 89 runner plants, 39 twins; `--selftest` green inside test-codegen (74 cases).

## Shard 17 temp-root census
Premise: reproduced (`tests/memfn/compile_class_selftest.py:42: tempfile.mkdtemp(`, K187b's new file). Fix: the house one-line `import pcrec_tmproot` after the sys.path insert (tests/lib is already on the path). No allowlist entry. Census green (2327 files, 447 sites); the selftest still passes (0 failed).

## Other sections
Mac, gcc-16, make test-codegen: red, but outside this branch. SABANCHOR line PASS. Failures: `empty .text` x26 + 7 group lines (run_case_spelling_identity.sh), residual_twins (0 pairs call twin; PLT plant not seen), size_term K100 (python 3.9 re parse). All are objdump/Mach-O or Mac python reads of the compiler's output. The branch diff vs 7e62eefe3 touches no src/, cli/, lib/ (0 files), and none of these three scripts reads a changed file (size_term mentions emit_sweep in a comment only). NOT proven at base by a run (no base build made); reasoned from the empty src diff. Cloud shards for these ran green, consistent with a Mac-only cause.

## Validation
- python3 -I scripts/m6read_check_sab_anchors.py: green.
- scan_bare_tmp census: green. compile_class_selftest: 0 failed.
- make strict CC=gcc-16: green (after a plain make).
- make test-codegen CC=gcc-16: SABANCHOR + temp-root-related parts PASS; red only on the Mac items above.
- make test-gentimeout CC=gcc-16: green (census line PASS).
- make test-memfn-simdfloor CC=gcc-16: green.
No runnable plant drill applies (no plant text changed).

## STATE AT HANDOFF
Branch lane/fixreds, one fix commit 2e81ad90c plus this report. Rulings file empty (re-read). Mac lock released.
OWED: none
