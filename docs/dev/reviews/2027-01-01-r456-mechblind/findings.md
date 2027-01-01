# r456 critic findings: lane mechblind at 26bc0aef7 (base 35646f20d)
Worktree build: HEAD is the subject, tree clean, no source newer than build/pcrec. R = /var/tmp/pcrec-pcrec/scratch/crit-mechblind

## F1 MEDIUM CONFIRMED - a suite's inner limit still scores a plant DETECTED. Class: a limit read as a verdict (Q3). FIX-NOW
tests/mech/run_sabotage_matrix.sh score_arm/arm_bounded; tests/revend/run_window_twin.sh:29 (1800 s).
Only the new PHRASE in a log makes an arm unmeasured. run_window_twin.sh's limit exits 124 with `checks failed: 1` and no phrase.
R/score.sh: the script's real functions (arm_bounded, timeout_only, arm_stopped, score_arm), the 1800 s limit shrunk to 3 s by a shim,
clean_verdict stubbed to "new" (the clean twin does pass here: 1 pass, 0 fail, 45 s). Output:
  `checks failed: 1` / `arm_rc=124 any_fail=1 any_unmeasured=0 bits=revtwin:1fail`   -> DETECTED, nothing measured.
It is S780's own second arm, and this change made that run longer (78 more rows). arm_rc already holds the 124 and nobody reads it there.
Fix: score_arm treats a recorded 124 with no failing line of its own as a timeout (general, no list of scripts); and the phrase in run_window_twin.sh.

## F2 MEDIUM CONFIRMED - the twin's E-VR check still passes empty. Class: K291's own (a check that counts nothing). FIX-NOW
tests/revend/window_twin.py:114 (the count is put in by text replacement), floor at the end of main().
The floor counts artifacts stamped VM_SEARCH "vm", not artifacts where the counter went in. R/twin_mut.py = the script with the replaced
text misspelled (what a rename in the emitter does): every evr column is 0, `exact hybrids whose search the VM finishes: 101 (floor 90)`,
FAILURES: 0, rc 0. The unmutated run prints evr 1371232 (not-rev-end) and 23630 (superset-hybrid), which nobody reads (CHECK-45).
Fix: require the replacement to hit once in every VM_SEARCH "vm" artifact (today 1 in each of the 133), or a floor on the superset/not-rev-end evr.

## F3 MEDIUM CONFIRMED - cloud_gather calls a shard with a sanitizer error a TIMEOUT. Class: a real red worded "not a verdict". FIX-NOW
tests/ci/cloud_gather.sh:117-122. The test for "another failure" greps only `FAIL`; the extractor (cloud_failures.sh) also keeps `FATAL:`,
`runtime error:`, `ERROR: AddressSanitizer`, `SUMMARY:` and `##[error]`, and a second section's `*** [..] Error`.
R/g1.log (one K236 timeout, an ASan overflow, a UBSan error, two make Errors) through record+gather:
  `RED: shard 1/1 TIMEOUT: a suite's own limit fired (rc=2); not a verdict on the code`
The run stays RED and the lines are listed below it, so no false green; the headline is wrong, on the very kinds (ubsan, asan) K292 came from.
Fix: any extracted line that is neither the phrase nor make's `*** [` is a failure; name the sections when more than one went red. Add the case to cloud_gather.test.

## F4 MEDIUM CONFIRMED (arithmetic) - suite limits now stand ABOVE their job's limit. Class: limits not nested (Q4). FIX-NOW or a ruling
tests/vm/run_subject_ceiling.sh LIMIT=3600 twice; tests/memfn/run_simd_floor.sh FLOOR_LIMIT=10800; tests/ci/cloud_kinds.tsv: test 50 min = 3000 s,
ubsan/asan 90 min = 5400 s. Only axes, mech and mechrows were raised. In `test` neither new limit can fire; in ubsan/asan the two ceiling limits add to
7200 s > 5400 s. Before, 1200 s and 2400 s each fitted in 3000 s. So on those kinds the step limit kills the whole shard instead of one suite saying TIMEOUT.
The mech arm does nest: 600+10800+1800 = 13200 < 14400 < 20400 (340 min); one row's plant arm plus its clean arm at the limit (28800) does not.
Fix: a per-kind limit from the environment, or raise test/ubsan/asan; and a check in tests/ci that compares the two.

## F5 MEDIUM CONFIRMED - a shard killed at its step limit hides the real failures it had printed. Class: as F3. FIX-NOW (small); the branch is older than the lane, F4 makes it likelier
tests/ci/cloud_gather.sh, the rc=none branch: never reads errors.txt. R/g3.log (`FAIL: wrong answer`, rc none) gives only
`RED: shard 1/1 TIMEOUT: no rc recorded ... not a verdict on the code`; the FAIL line is nowhere in the verdict.

## F6 LOW-MEDIUM CONFIRMED - sibling test that says it covers the VM hybrid and mostly does not. Class: K291. PLAN (or FIX-NOW: one more config)
tests/utfcheck/check.py config KW, "the capture-wrapped (P) (the VM hybrid)". R/pop.py over its 43 patterns: 33 vm/hybrid/dfa, 9 vm/hybrid/vm, 1 no prefilter.
The wrap puts the group at fixed places, so the DFA finishes. -futf-check in front of a hybrid's VM search is left with 9 patterns; no count or floor says so.
Also by reading: tests/codegen/run_form_census.sh:403 floors RX_VM_PREFILTER=hybrid (900) and nothing floors hybrid with VM_SEARCH "vm"; tests/compound/check_entries.py
FLOORS "hybrid" likewise. A VM_SEARCH row in the form census is the general guard.

## F7 LOW CONFIRMED (grep) - the timeout class is mended in 2 suites; 63 shell scripts under tests/ (sabotage rows left out) hold a literal bound of 300 s or more. PLAN
19 files compare a status with 124 anywhere; 2 suites print the phrase. Examples whose firing prints a plain FAIL: tests/endmark/run_b3_checks.sh:67 (600 s),
tests/memfn/run_d3floor.sh:39 (1200 s), tests/captures/run_split.sh:31 (900 s, a build), and run_simd_floor.sh's own traced build (600 s, a file the lane changed).
F1's general fix covers mech only where the suite passes the 124 on; one shared helper in tests/lib (run bounded, print the phrase) covers both readers.

## F8 LOW SUSPECTED - two of the "measured" bases look like cut-off times. DOC
run_simd_floor.sh: "2534 s" for a checker whose limit was 2400 s: it cannot have finished at 2534, so it is a cut run or the whole arm.
run_sabotage_matrix.sh: "14400 s is four times the slowest arm measured", but that arm was CUT at 3600 s (its true time is unknown); the slowest completed figure
quoted is 2889 s. The limits are still generous; the wording should say which figures are cut. Subject ceiling holds: 4 x 763 = 3052 <= 3600.

## F9 LOW CONFIRMED - changed runners leave cores unused. Class: PAR-1. PLAN
tests/revend/window_twin.py is serial over independent rows (45 s wall, 36 s user, one core of 16; no pool in the file).
run_simd_floor.sh defaults to 4 jobs whatever the box (nothing in Makefile, tests/ci or scripts sets SIMD_FLOOR_JOBS) and runs its two checkers one after the other;
it is the slowest checker named in K292. Under mech on a 4-core runner two rows at once give 8 jobs on 4 cores. Fix: tests/lib/procs_default.sh, as the ceiling script does.

## F10 NOTED
S4481 and S780 are now caught by an internal error in front of the site they name (said in their headers). The emitter's "primed" assertion and the sanitizer's view
of a hybrid's dead seed have no plant that reaches them alone.

## F11 LOW-MEDIUM CONFIRMED - REACH proves who finishes the search, not that the plant has anything to move. Class: K291/K289. PLAN (S3077: cheap FIX-NOW)
R/fool2.sh: each of 77 axis/harness flags (values from --list-axes; 24 are refused as spelled) added to each row's own cell, as "the next default move";
clean and planted artifacts compared under one output name (control: clean against clean is equal).
  S3077: REACH holds and the plant changes no byte under -fno-req-byte, -fno-req-run, -fno-req-handoff. Its expected stamp is RX_REQ_HANDOFF "none", which is also
         what a compile with no run or no handoff at all prints.
  S4481: the same under -fno-long-lookaround-dfa and -fprefilter.
  S780:  never (50 refused by the plant, 4 UNREACHED).
A move of WHO FINISHES (the brief's question) does read UNREACHED: the VM_SEARCH "vm" stamp is required in all three. The moves above would read UNDETECTED: red, but
naming the code and not the witness. For S3077, let REACH also show an admitted attempt-loop handoff (an `unbounded` line from the same script's --engine=vm section).

# PROBED AND HELD
- S3077 planted, run_handoff_reach.sh: 2 red, both `vm` cells (RX_REQ_HANDOFF unbounded); both `dfa` cells stay green. Clean: 27 pass, 0 fail. As the header says.
- S4481 planted: default compile rc 0, -fno-vm-free-search rc 1, "the machines hold a checker and the attempt records no lookaround product". As the header says.
- S780 planted: both §4 patterns compile by default and are refused (K176 guard) under the deny; the twin is red on 3 refused rows.
- S780, run_rev_end.sh whole on the planted tree: 3 red (both vm: cells "did not compile", and the floor: 40 cells of 56); the five default cells pass.
- run_atomic_diff.sh and run_kreset_diff.sh still cover what they say: of 83 and 33 patterns, 67 and 27 are vm/hybrid/vm, none is finished by the DFA with a VM program (R/pop2.py).
- Twin: window comparison is not empty on any exact hybrid (pf_cells > 0 on all 178); a refusal or a non-VM search under the deny is red.
- Clean run timed out: recorded `timeout`, the plant's arm becomes unmeasured, the row ANOMALY, exit 1 (ceiling 0). Arm wall, phrase beside a real FAIL: selftest rows present, hold by reading.
- No path to a green run found: both changed suites exit non-zero on 124; cloud GREEN needs rc=0 on each shard. cloud_gather.test: 36 passed.
- A mech shard with one timed-out row and one UNDETECTED row is not called a TIMEOUT (R/g2.out).
- Step limit 340 + 15 = 355 min job limit, under GitHub's 360.
FINDINGS COMPLETE
