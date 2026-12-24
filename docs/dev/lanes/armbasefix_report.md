# Lane armbasefix: the fixes of review r314 on the matrix's clean-tree scoring, 2026-12-23

## Summary

F1 to F9 are fixed, F11 and F12 are corrected in the rows' texts, F13 is fixed (under 20 lines).

**The acceptance gate (F6).** Of the review's 30 broken rules, the self-tests caught 14 and missed 16 before. Now 24 are
caught, 6 no longer have any code to break, 0 survive. 16 more broken rules, for the code added here, are all caught.
Run it: `python3 -I docs/dev/lanes/armbasefix_evidence/scoring_mutants.py DIR` (about 2 minutes).

The 6 with no code left, each with the reason it cannot matter:

| broken rule of the review | why it is gone |
|---|---|
| an included file asks for its own clean run | one clean run of the whole target; there is no per-file run |
| keys of other files not filtered | keys are compared whole, file and line; there is no filter |
| `encoding`: more than, against at least | `encoding` has no rule of its own (F9) |
| `encoding` scored like the rest | that is the rule now |
| clean record: a non-number kept | one place judges the number, and its own mutant is caught |
| `harness` clean run: flags not passed | the clean run is the arm's own command, flags and all |

## What was built

| finding | fix |
|---|---|
| F1 | `harness` goes through the same clean run as every arm: the row's whole target, once per target and flags. The per-file loop is deleted. Witness: row S1684's edit on arm `harness`, target tests/code/frag: DETECTED (2 failures; the review read UNDETECTED) |
| F2 | The root is stripped as given and with symlinks resolved; a key ends at the first `:N: ` and holds no blank; a clean run that ran no case is no control. All four shapes are self-test rows |
| F3 | The lock is a hard link to a file with the holder's pid. A dead holder is taken over, a live one is waited for once, at most MECH_CLEAN_WAIT seconds (the arm wall + 600). Lock, log or mark not writable: `err` with the reason in the cell |
| F4 | `boolops` records its count on the clean tree even without the oracle |
| F5 | MECH_PLANT_TREE is exported once for every arm; the hash in tests/rxtsource stands aside where it is set and the tree has no .git. S5251 is an inert plant in that region |
| F6 | One self-test: 24 scored cases, two key checks, six of the cached run and one of its reason in the cell. The stub arm reads its count from the tree, the compiler and the library |
| F7 | The locale check's `sed` is portable. It also reads a command after `{`, `!`, a backquote, a case label, `then`, `do`, `else`, `elif`, `if`, `while`, `until` and `xargs`. The three live sorts are guarded; S5252 holds it; K35's text is corrected |
| F8 | summary_lint skips only where the root has no `.git`. A checkout that git refuses is red (new self-test case) |
| F9 | `encoding` has no exception (its script is green on the clean tree: 14 passed, 0 failed). A compile failure the clean tree has too is not charged to the plant. A wall kill gives no count in `registry` and `memfnd27frame`. The end report names an arm whose clean run gave no count, and a DETECTED verdict names it too |
| F11, F12 | S150 to S152 say that the compiler refuses its own save list and that no check holds the answer; S745 names its real detector |
| F13 | A row's seconds leave out clean runs and waits. A reused scratch directory measures again when CC or a wall changes |

F9's `registry` and `memfnd27frame`, and F4, were driven with the real arm text on stub trees: a wall kill reads
unmeasured, a real red still counts, `boolops` red without the oracle counts, green without it skips.

## Checks run

Exit codes read directly, all 0: make strict, test-codegen (23 of 23 scripts), test-rxtsource (304 passed), test-doc-lint,
test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population, scripts/m6read_check_sab_anchors.py,
scripts/check_matrix_arm_bounds.py, scripts/check_sab_reach_arms.py and its self-test, summary_lint's self-test (53 cases).

Matrix rows run here at 2508824a5: S5251 UNDETECTED as declared (rxtsource 0 fail; the review saw 1 for such an edit), S5252
DETECTED (codegen 1), S198 DETECTED by `harness` alone (1) with `rxtsource` 0, as its header says, S1684's edit on
`harness` DETECTED (2). The clean codegen run took 77 s and is not in S5252's seconds.

Not run: macOS (none here), so F2's symlink case and F7's `sed` are shown on Linux only. No full `make test`
locally; it is dispatched to the cloud.

## STATE AT HANDOFF

Done; branch lane/armbase, main merged at 3b0834c8d. armbasefix_rulings.md held no ruling. No compiler source moved.
S5253 to S5255 are unused. A mech run that holds S668 or S689 is still red until K229 is settled. The per-row
seconds are lower from now on, so the shard table's next reweight will not count the clean runs a shard pays (the
review's estimate for the worst shard: 4,300 to 6,400 s of the 10,800 s limit). OWED: the cloud `test` and `mechrows` runs named
armbasefix, dispatched as this lane's last act; their verdicts reach main.
