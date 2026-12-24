# CRITIC scoring

## Read
tests/mech/run_sabotage_matrix.sh: all 126 arm bodies of run_arm (every one, not a sample), run_one's verdict block, the clean-tree functions, the end-of-run report. tests/harness/run.sh: every printing line and all record_fail call sites' file argument. Drivers (real functions extracted with sed, stub or small real trees): t1.sh .. t8.sh, mut.py, report.sh in this directory. The matrix file is called RSM below.
Leak: my session context showed titles of later main commits ("K229: the n2sample arm is red on the clean tree", "K225 delivered"). Not used as evidence.

## Findings

### SCORING-1 CONFIRMED, missed-detection, effort S. RSM:1382-1391
A failure in an included `.rxt` FRAGMENT is compared with a clean run of the fragment ALONE, and some fragments fail alone on a clean tree.
- Input: real plant S1684 (tests/harness/run.sh) applied by lib/replace.py, harness arm, target tests/code/frag, real corpus files (t6b.sh).
- Observed: the plant fails frag_code.rxt:4 and pin4_leaf.rxt:6. The clean run of the same target is 9 passed, 0 failed. Verdict: UNDETECTED, `clean-tree-fails-the-same:2`.
- Expected: DETECTED.
- Why: both files expect a refusal that only their entry file's context gives. Alone, frag_code.rxt, pin3_mid.rxt and pin4_leaf.rxt each fail on the clean tree (t5.sh R10). The `*.rxt` test does not mean "can run alone"; the comment says only a non-.rxt fragment cannot.
- Reach today: S1684 itself names `code`, not `harness`. My grep counts 66 harness rows with no target; they run the whole corpus and so these files.
- Fix: never answer `base` from single-file runs alone. Before `base`, confirm against one clean run of the row's whole target.

### SCORING-2 CONFIRMED, false-detection, effort S. RSM:1355
The key regex is greedy, so a failure line that quotes a second path keeps an absolute tree path in its key. The same failure on the clean tree then never matches.
- Input: an inert plant; `include "nofile.rxtin"` at the head of a .rxt on both trees; the real run.sh (t5.sh R1).
- The line: `T/noinc.rxt:1: HARNESS FAILURE: pcrec --list-source failed ...: pcrec: [value-shape] T/noinc.rxt:1: ...`. The key becomes `noinc.rxt:1: HARNESS ... T/noinc.rxt:1`.
- Observed: DETECTED `(clean-tree-fails:1+)`. Expected: UNDETECTED. An unparseable first line prints the same double-path shape.
- Needs a corpus file whose head is red on the clean tree.
- Fix, tried (t8.sh): strip the root first, then match `^([^:]+\.rxt[a-z]*):([0-9]+): `. R1 then reads UNDETECTED.

### SCORING-3 CONFIRMED on Linux with a symlinked scratch root, false-detection + portability, effort S. RSM:1357
Fragments are printed by their REAL path, but only the given spelling of the root is stripped.
- Input: an inert plant, a red fragment on both trees, MECH_SCRATCH reached through a symlink (t5.sh R6 `.rxtin`, R7 `.rxt`).
- Observed: DETECTED both times. The same trees without the symlink read UNDETECTED (R3, R4).
- On macOS /var is a symlink to /private/var and the default scratch root is under /var/tmp, so I expect this to be the default there (not run on a Mac).
- A root spelled with `//` does the same for a row with no target (t2.sh H11, stub harness).
- Fix, tried (t8.sh): strip the `pwd -P` root too. R6 and R7 then read UNDETECTED.

### SCORING-4 CONFIRMED, false-detection, effort S. RSM:1385
A clean run that ran NO case is accepted as a clean pass.
- run.sh on a missing file prints `cases passed: 0`, `cases failed: 0` (t4.sh missing-file). The check only wants a `cases failed:` line, so every plant key is then "new" (t2.sh H9: DETECTED).
- This is what turns the bad file names of SCORING-2 and SCORING-3 R7 into detections instead of an ANOMALY.
- Fix: require passed + failed > 0, or `err`.

### SCORING-5 CONFIRMED, missed-detection, effort M. RSM:1335
`encoding` compares only counts.
- Plant 1 failure, clean 1 DIFFERENT failure: UNDETECTED. Plant that makes the script stop early with 1 failure, clean 2: UNDETECTED (t2.sh E1, E2, stub script).
- run_encoding_checks.sh has such early stops (`finish` after "pcrec not built" and after "block extraction failed").
- Needs a standing red in that script. 9 rows name the arm.
- Fix: compare the FAIL lines' check names, or treat it like every other arm (red on clean = unmeasured, ANOMALY). The second is one rule fewer.

### SCORING-6 CONFIRMED, missed-detection, effort S. RSM:2416
`boolops` on a host without libpcre2: a real red reads ANOMALY.
- The plant side scores a red even with a SKIP line ("a red from the parts that need no oracle still is one"). The clean side has 0 failures and a SKIP, so it calls skip_arm, records nothing, and clean_verdict says `no-count`.
- t1.sh, plant 2 / clean 0 + SKIP: `ANOMALY (... boolops(clean-tree:no-count))`. The old scoring read DETECTED. 58 rows name the arm.
- `framebuffer` has the needed `[ -z "$CLEAN_RUN" ]` exception; `boolops` was missed.
- Fix: the same exception, or let skip_arm under CLEAN_RUN record the count.

### SCORING-7 CONFIRMED, cost (hang), effort S. RSM:1276-1285
The lock wait has no owner check and no bound.
- Holder killed with -9: the waiter was still waiting 12 s later for a 4 s job (t3.sh L1). The stale-lock sweep runs only at the start of a later run that reuses the scratch.
- mkdir failing for another reason (unwritable directory): loops with no message (L3).
- `.done` cannot be written (mv stubbed to fail, as on a full disk): the clean arm is run again and again, 780 times in 3 s for a trivial command (t7.sh).
- On the cloud this ends only at the 180 min step limit.
- Fix: write the holder's pid in the lock and take over when it is dead; run the command once, and return `err` if the log or the mark cannot be written.

### SCORING-8 CONFIRMED, missed-detection / false-detection, effort S. RSM:1281, 1327, 1366
A cached clean result outlives what it was measured under. The keys are the arm name, or target + flags.
- A clean run cut by the arm wall is stored as done. With the wall raised, same MECH_SCRATCH: still ANOMALY (t3.sh L4).
- CC changed to one the clean tree fails under, same MECH_SCRATCH: still DETECTED (L4).
- Not in the key though the arms read them: CC, MECH_ARM_WALL, MECH_G2P_REC_WALL, JOBS, INNER_PROCS, the oracle's presence. No row file sets them, so within one run they are constant. Only a caller-supplied MECH_SCRATCH is exposed.
- Fix: do not mark a run without a count as done for later runs; put those variables in the _clean stamp beside the SHA.

### SCORING-9 CONFIRMED, missed-detection, effort S. RSM:1602-1605
The compile-failure test reads the plant's whole log, so a compile failure the CLEAN tree also has becomes the plant's.
- t2.sh H5 (stub harness): the clean tree has one case whose C does not compile; the plant adds a wrong answer at another line. Verdict: `ANOMALY (the plant does not compile ...)`. Expected: DETECTED.
- Reaches `harness` and `encoding` only (the other arms need a clean count of 0).
- Fix: skip the test when the clean log matches it too.

### SCORING-10 CONFIRMED, false-detection, present before this change, effort S. RSM:3310, 4020
Two arms still read a wall kill as a detection, against the ARMT comment ("rc 124 ... never a detection").
- `registry`: compliance_section.py killed at the wall sets cf=1. t7.sh: DETECTED, `registry:0fail/3pass+compliance-FAIL`.
- `memfnd27frame`: killed after its `checks failed: 0` trailer, rc 124 becomes f=1. t7.sh: DETECTED.
- The clean tree finishes in time, so the new control does not catch either.
- Fix: rc 124 gives no count.

### SCORING-11 CONFIRMED, maintenance, effort M. RSM:1398, 1613
The two self-tests kill 14 of 30 rule mutants; 16 survive (mut.py). Survivors:
- keys: the `lost` rule dropped; a clean run without a summary accepted; a fragment asking for its own file; keys matched as a prefix (:5 inside :55); keys of other files not filtered.
- verdict: harness `base` read as `new`; harness `err` read as `new` (neither self-test sends the harness suite through clean_verdict).
- clean run: the PLANT's tree used; the PLANT's compiler used; the plant's work dir used. With the plant's tree every red compares with itself.
- record: empty log accepted; non-number kept.
- cache: no lock; never reused. Harness clean run: flags not passed; flags not in the key.
- Fix: have the stub arm take its count from a file under `$tree`, `$pcrec` and `$lib` (kills the first two of the clean-run three), and add harness cases to the second self-test, with SCORING-1 to 4 as rows.

### SCORING-12 CONFIRMED, maintenance, effort S. RSM:4482-4492
The end-of-run report misses two kinds of trouble (report.sh, constructed logs).
- An arm whose clean run recorded nothing prints only its time.
- A `harness-*` log with failing cases prints only its time: the test wants a line starting `arm`.
- Also, a DETECTED verdict names arms red on the clean tree but not arms whose clean run gave no count; those show only in the cell (t7.sh).

### SCORING-13 CONFIRMED, false-detection, low, effort S. RSM:1355
VERBOSE=1 in the caller's environment makes run.sh print `PASS T/x.rxt:3: ...`, which parses as a failing key with an unstripped root. Inert plant on a red base: DETECTED (t5.sh R8). Dropping `PASS ` lines fixes it (t8.sh).

### SCORING-14 SUSPECTED, missed-detection, low. RSM:3410
`pc4` counts with grep -c, so a clean run cut short with a non-empty log and no FAIL line counts 0, and a cut PLANT run reads UNDETECTED (t1.sh with a stub binary, "2 full 0 cut" and "0 cut 0 full"). The real program buffers its other output, so a kill probably leaves an empty log, which is handled. A kill after a flush would confirm. Fix: require its `pc4: 1:n fold` line.

### Is there a simpler general form?
Yes, for `harness`: one clean run of the row's whole target, same command as the plant's, cached by target + flags; strip both spellings of the root; compare key sets. That removes the per-file loop, the fragment case and SCORING-1, and lets harness_clean_log go through run_arm like every other arm. The 66 target-less rows would share one run. Cost not measured: a red targeted row pays its whole target once instead of one file. If that is too dear, keep the per-file run as a fast path to `new` only, and confirm `base` on the whole target.
For `encoding`: drop its exception (SCORING-5). Then there are two rules: key sets for the corpus, zero for everything else.

## PROBED-AND-HELD
- 125 arms (all but harness) driven through the real run_arm, score_arm, clean_verdict and verdict block with stub scripts, 7 plant/clean combinations each (875 verdicts). Clean green: 125 DETECTED. Clean red: 124 ANOMALY and `encoding` UNDETECTED on equal counts. Clean run with no trailer: 124 ANOMALY, only pc4 differs. Clean empty log: 125 ANOMALY. Plant green: 125 UNDETECTED.
- Clean SKIP with a 0 count: the 10 arms that call skip_arm read ANOMALY; the other 115 read DETECTED. For the diff arms that print SKIP and a 0 trailer without an oracle, the plant skips in the same environment, so I found no false detection.
- No arm body calls score_arm twice in one run; the awk takes the last record of a name.
- Real run.sh failure shapes, 11 runs: wrong answer, no-match expected, pattern error, .rxtin fragment, .rxt fragment, compiler missing (CC=false), pcrec crash, parallel, whole tree: all keyed. Only the double-path shape (SCORING-2) is wrong. The whole-batch lines without a line number are followed by record_fail for each case (read, not run).
- No key parsed: ANOMALY. Clean harness run with no output: ANOMALY. Same base red with a plain path: UNDETECTED, also through a symlinked root.
- One key, 8 callers at once: the command ran once.
- framebuffer without asan, plant 1 / clean 0: DETECTED. SAB_EXPECT=UNDETECTED with only a red arm: ANOMALY, not a pass.
- Arms that build inside the shared clean tree: g2gate, memfnd27frame and simdfloor all make build/libpcrec_mftrace.a. mk_mftrace_lib.sh builds in a temp dir and moves the file into place, so a reader sees a whole file when both are on one file system. The other make calls I found in arm scripts use their own BUILD_DIR or a copied tree. My grep covered the 122 scripts the arms name, not scripts those call. No row file's text matched a make or a redirect into $TREE in my grep.
- MECH_PLANT_TREE skip needs both the variable and no .git (read). No row's SAB_FILE names m6read_check_sab_anchors.py, check_sab_reach_arms.py or tests/mech/, so I found no row that lost its detector this way.
- bash 3.2: `"${arg[@]}"` empty under set -u (RSM:1368) would abort, but run_arm's `target_arg` has the same shape and runs first, in the base too. Not run: no bash 3.2 here.
- Flaky arms: one clean run cannot tell a flaky plant red from a detection. Not a regression; not probed.

## End
CRITIC COMPLETE
