# Coordinator's verification (inline)

- POP-1 HOLDS. `((?=abc)z)`, features lookaround: 38d7ee8ee gives vm / hybrid / vm, the subject `dfa` with NCAPS 2, the subject with
  `--engine=vm -fprefilter` vm / hybrid / vm (C differs from 38d7ee8ee's in RX_ENGINE_SEL only). `tests/endmark/b3_rows.rxt`: blocks=10 hybrid=8.
  Trial fix (third run also where the artifact is `dfa`) on a borrowed copy, all 24 files that hold the 86 DFA blocks with groups:
  0 cases failed, hybrid = blocks in every file. vm_rerun_check.sh then reds on its own pinned `hybrid=2 cases passed=7` only.
- CHECK-4 HOLDS (E2, -ne to -gt): run on top of the trial fix, no FAIL beyond the one the fix itself brings. X1 not re-run.
- CHECK-1, CHECK-2 counts HOLD from the 8,979-row sweep: 451 + 563 groupless VM blocks, 431 of them forced, so 583 on auto choice; 809 + 451
  = 1,260 on-VM hybrids; 1,380 + 563 = 1,943 on the VM with no prefilter. `^pattern` lines 7,599 (2026-12-01) and 9,633 (subject).
  `(?:a|(b))+c` is vm / hybrid / vm. CHECK-2's count of VM entries (0 against 3) was not re-run.
- CHECK-3, POP-2 HOLD by reading run_size_log.sh: the `sed` stops at plain-dfa; `hybrid` is read by nobody. The sweep has no `vm dfa` block that is not a hybrid
  (601 of 601), so with POP-1's fix hybrid = blocks on the whole corpus.
- matrix-2, matrix-4 HOLD: scen.sh R G G T and R G G Z give ANOMALY; G V R G gives DETECTED; V G G V gives UNDETECTED; controls G V G G DETECTED, G G G G UNDETECTED.
- matrix-5 HOLDS: RXTVM occurs in run.sh, run_size_log.sh, vm_rerun_check.sh, the Makefile, S6065, two CLAUDE.md files and the matrix script, and nowhere that tests the matrix script.
- matrix-6 REFUTED as an open question: the lane's report records S153, S160, S178, S602, S3407, S-U9 run on the cloud under the earlier, wider rule and still UNDETECTED.
  The narrow rule re-runs a subset. POP-1's fix adds third runs in tests/recursion, so S160 alone needs one more run after it.
- matrix "mechtrim adds no rows" is WRONG: it adds S6083 and S6084.
- matrix-1's saving is smaller than it reads: the re-run adds 18 % to a run (607.8 s to 716.7 s), so one run wins where more than 15 % of rows are green in run 0. The lane's
  plants.tsv: 31 green of the 158 rows run on their whole target (20 %). By time it is about even; the case for it is the simpler and symmetric verdict.
