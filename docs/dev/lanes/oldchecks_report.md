# Lane oldchecks: K171, K35, K145, K131, K26 (faults in our own checks), 2026-12-23

## Summary

| entry | reproduced first | result |
|---|---|---|
| K171 | yes (red-base demo below) | fixed: the matrix's `harness` arm detects only a case key the clean tree does not fail |
| K35 | the population drop: NO on this box (glibc 2.43); `comm` under the ambient locale: yes | fixed: 47 sites guarded, the check widened |
| K145 | yes (`timeout 20` rc 124 on the main tree's script) | fixed: `oracle none` blocks are skipped unrun |
| K131 | no | closed: fixed by fe04f2465 (2026-11-21) |
| K26 | no (LSan reports the control) | closed |

## What was built

- **K171.** Class: a check scoring an absolute failure count with no control run. tests/mech/run_sabotage_matrix.sh: `clean_baseline KEY CMD` is the one home of a clean-tree baseline (the `encoding` arm uses it too). `harness_new_fails` compares failing case keys (`file:line`, `file:lost`), running the clean tree only for the files the plant failed and stopping at the first new key; a fragment falls back to the row's whole target. A comparison self-test runs at every matrix start. Cost: a row with a `harness` arm now builds the clean tree (10.5 s at 3 CPUs); a detected row adds one clean run of one failing file (33 s for litscan/spanarms.rxt, 3193 cases); no baseline is run when the plant fails nothing.
- **K35.** Class: a tool that reads or makes an order under the ambient locale. All `sort`/`uniq`/`comm` command words in shell scripts under tests/ and scripts/ are `LC_ALL=C` (47 substitutions; sabotage row files excluded, their strings are reach probes). The [K35] check in run_codegen_tests.sh now reads every shell script there, all three commands (329 sites, 346 scripts; floors 270 / 300). Against the unfixed main tree it names 46 lines.
- Populations, en_US.UTF-8 and C, before the change (equal, so equal after): CLAUDE.md paths 511, docs family dirs 78, san scripts 48, mech row ids 2041, spec_extract names 54, K50 manifest patterns 172. `sort -u` over the 8,194 corpus pattern lines: 6,321 under both (uutils and GNU). `comm -23` of two `LC_ALL=C`-sorted pattern files read under en_US: GNU comm 6,227 lines, the true difference 3,161.
- **K145.** verify_rxt.py skips every case of a block holding `oracle none`, wherever the line sits, and counts it (`oracle-none`). rxt_format.md §3.1¶2 says so. Two rxtsource rows: the witness, and a control that python does not finish it without the lines. `tests/litscan/verify_rxt.py`, the file the entry names, does not exist.
- **K131, K26.** Entries closed with evidence; the stale K26 comment in the Makefile and a dated note in docs/testing.md.
- Sabotage rows S5166 (verify_rxt skip) and S5167 (bare `comm`); mech shard table reweighed. S5168-S5170 unused: the K171 comparison lives in the runner, which a row's plant tree cannot reach, so it has the self-test instead.

## Found, not fixed (no numbers taken)

1. **The mech `codegen` arm is red on every plant tree.** `scripts/m6read_check_sab_anchors.py`'s runner-plant half runs `git ls-files`; a plant tree is `git archive | tar` with no .git, so [SABANCHOR] fails ("runner plants checked: 0"). Every row naming `codegen` therefore reads DETECTED whatever its plant does, and an expected-UNDETECTED one reads NOW DETECTED. Seen in S5167's KEEP=1 log; introduced by the plant half (6d804513b, 2026-11-24). S5167's own red is real (its log names `cloud_san_check.sh:19`), but its matrix verdict cannot go green-to-red until this is fixed. Same class as K171: the arm has no clean-tree baseline.
2. **S151 reads NOW DETECTED on today's tree**, correctly: the plant now trips pcrec's "region's save list was counted as N slots and holds M" internal error (corpus 16fail/2253pass), and the clean tree passes those files. Its `SAB_EXPECT=UNDETECTED` is stale; S152 likely too (not run). Not flipped.
3. **uutils `comm` 0.10.0** (this box) compares lines with their newline, so `LC_ALL=C sort` output holding a line followed by the same line plus a TAB reads "file is not in sorted order" (rc 1) and a wrong difference. GNU comm is correct. No current site is known to feed it such lines.
4. `scripts/tests/gestalt.test`: 65 pass, 60 fail, identically on c2da7b47c (the box's disk is at 86% and every row gains a `disk` word).
5. The baseline is one clean run: a load-dependent failure under the plant that the single-file clean run does not repeat still reads as detection.

## Checks run

Green (rc 0): make strict, test-codegen, test-doc-lint, test-spec-history, test-claudemd-size, test-cloud-population, cloud-check, test-ci-shards, test-rxtsource (304/0), run_encoding_checks.sh (14/0), tests/memfn/run_targets.sh, test_queuemon.sh, design_move/cloudrun/verdict/boxlock/lanewatch/check_docs_subdir/queuemon/fullsuite_job/statusline tests, m6read_check_sab_anchors.py, check_sab_reach_arms.py --selftest. test-cloud-population and cloud-check were red once, before the reweigh.

Sabotage matrix, one row at a time:

| row | result |
|---|---|
| S5166 | DETECTED, rxtsource 1fail/303pass |
| S5167 | DETECTED, codegen 2fail (K35 names the site; the other is finding 1) |
| S11 | DETECTED, corpus 21fail/35pass |
| S1197 | DETECTED, corpus 10fail/27pass |
| S121 | UNREACHED (expected) |
| S3407 | UNDETECTED (expected), corpus 0fail/3193pass |
| S151 | NOW DETECTED (finding 2) |

K171 red-base demo (a scratch clone with one wrong cell committed to tests/litscan/spanarms.rxt, row S3407): the new runner reads `corpus:1fail/3193pass(clean-tree-fails-the-same:1)` UNDETECTED (expected), rc 0; main's runner on the same tree reads NOW DETECTED, rc 1.

Not run: make test, any queue job. Logs: /var/tmp/pcrec-pcrec/scratch/oldchecks/.

## STATE AT HANDOFF

Complete on lane/oldchecks, not merged. Rulings file: no entries applied (empty of R-n). Dispatched: cloud `test` run `oldchecks` on the final commit; its verdict is OWED.
