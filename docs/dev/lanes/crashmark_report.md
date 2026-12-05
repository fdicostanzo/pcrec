# crashmark report ([CRASH-MARKERS])

STATE: delivered, make test OWED (queue job `441-crashmark-test`)

## Premise test

Premise: "the reports are tests that crash on purpose as reached-markers, so `_exit(N)` removes them."
Counted by producing path BEFORE any edit (each report's `ExecutablePath` and `Signal` line, `grep -m1`;
list at `$PCREC_TMPDIR/scratch/crashmark/census.txt`). /var/crash held 3,397 entries at the start (3,394 ours,
`gnome-shell`, `perf`, `timeout` not ours; 3,398 after my own one probe, see Measurement).
Result: the premise is mostly FALSE. By signal: 2,344 SIGSEGV (11), 592 SIGILL (4), 186 SIGABRT (6), 172 python
tracebacks (no signal). Almost every signal is the thing a check reads (a guard page, a spec'd `__builtin_trap`, a
K33 stack overflow, a forced-allocation abort), so `_exit(N)` cannot replace it. A pure "this line was reached"
marker was found at NO site (see Census). `_exit(N)` is also useless against apport for the signal sites: ulimit -c 0
does not stop the report (apport line 281 only skips the core file, the .crash is still written), and `chmod 0111`
on the binary does NOT stop it either (probe below). What does stop it: `prctl(PR_SET_DUMPABLE, 0)` in the dying
process (probe below; the signal and the wait status are unchanged).

## Census

Producing groups (reports; signal; who; is the signal the thing tested):

| reports | signal | producer | signal tested? | disposition |
|---|---|---|---|---|
| 2,160 | 11 | `memfn/tests/run_g2_mfind.py` plant drivers `drv-*` (45 plants x 48 runs; guard-page FAULT class) | yes (FAULT = a signal, the runner reads it) | nodump in `memfn/tests/g2/g2_mfind_driver.c` |
| 486 | 4 | `tests/code/d27/run.sh` TRAP rows (`*_traps.bin`, 9 per run x 54 runs) | yes (spec §11.4 / §11.9 traps) | `-include tests/lib/nodump.h` on the driver compile |
| 52 | 4 | `tests/code/run_code_tests.sh` `trap_row` (`drv/tr`) | yes | same flag |
| 53 | 4 | `tests/callouts/checks.c` `checks trap NAME` | yes (runner reads 132/133) | nodump.h |
| 173 | 6 | `tests/core/alloc_check.c` forked trial children (also built as `f6b_alloc_check` by `tests/resource`); post-loop trials die in `src/core/sb.c` abort() by design | yes (K7 class: signal number is reported) | nodump.h |
| 56 | 11 | `tests/growth/growth_driver.c` LIMIT cells | yes (the runner reads the death) | nodump.h |
| 52 | 11 | `tests/thread/ts4_driver.c` default arm (K33 stack overflow, pinned as expected to die) | yes | nodump.h |
| 172 | none (python) | `tests/core/start_readers_check.py` under mech sabotage trees: `git ls-files src` fails (no .git in the tree copy) and the uncaught CalledProcessError is apport's python hook cue | rc only | message + `sys.exit(1)` (same rc 1) |
| ~100 | 11/4 | lane scratch (`crit-*`, `u2e2b*` drivers `b5/t`, `mdrv`, one-off `*.py`), `pcrec` itself crashing under a sabotage plant (17) | lane scratch / plant is the test | not touched (see Left) |

Source grep for markers (`__builtin_trap`, `abort()`, `raise(`, NULL writes) in tests/ and scripts/: the emitted
`__builtin_trap` is the product's contract (src/gen, NOT changed). `tests/core/scope_check.c` ALREADY does the
`_exit(N)` pattern (it defines `abort()` as `_exit(REFUSED_RC)`). `partition_check.c:55` and `memgate/mg_drv.c:151`
abort() on a test-setup misconfiguration (never reached today, no reports from them); `tests/findall/iter_drv.c`
abort() only on a failed allocation. Left as they are, listed. Sabotage plants S1721 (`code_falloff_segfaults`) and
S256/S255/S262 read the signal. Product paths that trap or abort BY DESIGN and were not changed: the call-site trap
(compound.md §A.14 row 8), the spec'd callout return traps (§11.4¶2, §11.9¶4), `sb.c` detached-buffer abort().

## Fix

`tests/lib/nodump.h` (new): a constructor that calls `prctl(PR_SET_DUMPABLE, 0)` (Linux only, empty elsewhere).
Used by `#include` in the drivers we own (growth_driver.c, ts4_driver.c, checks.c, alloc_check.c) and by
`-include` on the compile of GENERATED mains (d27 `run.sh` driver_match compile, `run_code_tests.sh` trap_row);
`memfn/tests/g2/g2_mfind_driver.c` carries its own 5-line copy (the kit tree does not include pcrec's tests/lib).
`tests/core/start_readers_check.py`: `src_files()` reports a failed `git ls-files` on stderr and exits 1 instead of
raising (same exit code, no traceback). No `src/`, `cli/`, `lib/` edit, no spec hunk (no caller-visible change,
no abi bump). Commit e395fadd3.
Finding for the owner (not fixed): in a sabotage tree with no .git every plant whose witness is
start_readers_check.py "fails" because the check cannot list `src`, not because the sabotage was seen. That reads
as a K35 shape (a control that fails for a reason that is not the witness). It was already the case before this
change; the exit code is unchanged, so no row moved.

## Measurement

- Mechanism probes (scratch, mine): `chmod 0111` binary then `abort()`: ONE report written (that is the single
  /var/crash entry I created, `..._scratch_crashmark_ab.1001.crash`; I did not touch it, it is yours to sweep);
  `prctl(PR_SET_DUMPABLE,0)` then `abort()`: rc 134, "Aborted" without "(core dumped)", zero reports.
- /var/crash at start 3,397; before the suite runs 3,398 (the probe).
- Suites run on the branch after the change: `make test-callouts` (101 passed, 0 failed), `test-thread`, `test-code`
  (126 passed, 0 failed), `test-resource` (48 passed, 0 failed), `test-codegen` (22/22 scripts passed). /var/crash stayed at
  3,398 across all of them although they run every code TRAP row, `checks trap`, the ts4 default arm and
  alloc_check. Per-run expectation read from the census (unique temp roots): a make test used to add about 10
  code-test reports (9 d27 trap bins + `tr`), ~1 `checks`, ~1 ts4, 1-3 alloc_check, ~1 growth, plus the g2 mfind
  plant run (45 per run) where that tier runs; the box queue's other jobs add theirs (attribute by path).
- OWED: the full `make test` delta, queue job `441-crashmark-test` (before list written by the job at start:
  `$PCREC_TMPDIR/scratch/crashmark/job_before.lst`, start time `job_t0`; after = `ls /var/crash` minus that list,
  grouped by ExecutablePath). Expected from ours: 0.

## Left for the owner

- /var/crash still holds the 3,397 old reports (240 MB) and my one probe report; a root cron or `rm` (not in my scope).
- Not covered, sources not touched: lane scratch drivers and one-off python scripts under `scratch/` (~100), the
  compiler `pcrec` dying under a sabotage plant (17; the death is the plant's detection), `m6read_check_sab_anchors.py`
  (12), `verify_rxt.py` (8) tracebacks in mech/scratch trees. Expected from ONE make test after this change: 0 from
  our test tree if the OWED run confirms; mech runs (a separate job) still add sabotage-tree python tracebacks other
  than start_readers_check.py and any plant that crashes the compiler.
- Any NEW deliberate-crash driver must include `tests/lib/nodump.h` (or `-include` it for a generated main).
- Caveat on the lever: non-dumpable also hides the process from same-uid ptrace/`/proc/PID/environ`; debug a crash by
  building the driver without the include.

## STATE AT HANDOFF

Head: see the handback message. Branch lane/crashmark, report committed. Rulings file empty, last R-n: none.
OWED: queue job `441-crashmark-test` (make test, niced, perfrun label crashmark-test; `bash -n` and `--dry-run` done).
Read its verdict with scripts/verdict / `grep -E '\*\*\* \[(Makefile:[0-9]+: )?test-'` on its job.log.make, then
fill the "after" count in Measurement. Touched-suite targets run green on the branch: test-callouts, test-thread,
test-code, test-resource, test-codegen (above). NOT run on the branch: test-core, test-growth, the g2 mfind tier
(all inside the owed make test; g2_mfind_driver.c and growth_driver.c were built only by that run).
