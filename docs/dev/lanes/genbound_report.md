# genbound — bound every generated-matcher run in tests (D203, D45)

## Premise test
Re-derived by grep over `tests/**/*.sh` (patterns: `"$X/{t,drv,m,tv}"`, the names gen_cc links to via `-o`, then per-name greps for agree/bnd/mix; exclusions: lines already via gen_run / `$TIMEOUT_BIN` / watchdog, compiles, `[ -x ]`, comments). Result: 28 unbounded execution sites in 10 files, not the report's 8 in 7. Delta vs land1205ctri's list: it counted only `< cells` driver redirects; the same bug class also sits in per-cell `got="$("$d/t" ...)"` captures (kreset 6, mline 2, gstart 4, n1_budget 2, encoding_checks 3, backref 2) and cli `$d/mix`. Already bounded and left alone: tests/harness/run.sh `run_case_loop` (coreutils timeout by design, its comment), tests/callouts (`$TIMEOUT_BIN`), run_lookaround_diff.sh (fixed by land1205ctri). tests/code/d27 and tests/bench/run_bench.sh are not matcher runs of this class (d27 `$T` is a timeout prefix variable; bench uses run_bdriver with $RUN_TIMEOUT). Not searched: C-side or python drivers launching matchers.

## Sites
| file | lines (pre-edit) | shape |
|---|---|---|
| tests/atomic_groups/run_atomic_diff.sh | 395-397, 687 | batch driver, 3 arms + entries |
| tests/families/module_diff.sh | 76 | batch driver (sourced by run_quoting/named/... diffs) |
| tests/backrefs/run_backref_diff.sh | 240, 343, 386, 487, 622 | batch driver x3, per-subject x2 |
| tests/backrefs/run_dupnames_diff.sh | 171 | batch driver |
| tests/assertions/run_kreset_diff.sh | 277, 284, 395, 490, 564, 627 | per-cell x5, batch x1 |
| tests/assertions/run_mline_diff.sh | 210, 217 | per-cell |
| tests/assertions/run_gstart_diff.sh | 240, 247, 356, 461 | per-cell |
| tests/codegen/run_n1_budget.sh | 92, 93 | single-shot |
| tests/codegen/run_encoding_checks.sh | 259, 2539, 2640 | per-cell, agree driver, bnd driver |
| tests/cli/run_cli_tests.sh | 1705 | mixed-artifact TU |

## Fix
Per-pattern / per-batch sites: `gen_run "<label>" <bin> < in > out || { bad "... (RUN-FAIL rc=$?)"; continue; }` (the run_lookaround_diff.sh shape; a hang is a scored failure naming the pattern with the watchdog rc, 124 = wall/CPU kill). Per-cell inner loops (thousands of calls): `"$TIMEOUT_BIN" "$(gen_run_secs)" bin ...`, the form gen_timeout.sh's own gen_run_secs comment (b) and the harness prescribe for cheap-shape inner loops (gen_run costs ~80 ms per call, measured: 10 calls 0.82 s); a timeout yields an empty capture, which the existing comparison scores as a divergence. Bounds are the global defaults (10 s / 60 s sanitizer); no site needed a longer one, none raised. No new mechanism, no spec/abi effect.

## Drill
Drill compiler `loopcc.sh` (scratch): links of `*/drv`, `*/t` become `for(;;);`, everything else real gcc; GENRUNTIMEOUT=2 GENCPU=2.
- dupnames: before (HEAD copy) the run hung until my watchdog killed it (CPU 40 s, rc=123); after: every cell scored `FAIL: '...': the batch driver hung or failed (RUN-FAIL rc=124)`, `checks passed: 1, failed: 5`, rc=1, returns in seconds.
- module_diff via run_quoting_diff: before: hung to watchdog CPU kill (30 s, rc=123); after: `FAIL: q01: driver failed (RUN-FAIL rc=124)` per pattern (each hang costs the 2 s bound, so my 60 s wall cut the loop; with the default bound each is 10 s).
Unplanted, green with legitimate cells under the bound (local, niced, PROCS=2): `make test-atomic test-backrefs test-assertions` rc=0 (log $PCREC_TMPDIR/scratch/genbound/suites.log, no `*** [test-` lines).
Also green locally: `make test-codegen test-cli` rc=0 (suites2.log, 0 `*** [test-` lines), `make test-encoding-checks` rc=0, `bash tests/families/run_quoting_diff.sh` rc=0. `bash -n` clean on all 10 files.

## STATE AT HANDOFF
Head: the commit holding this report on lane/genbound. Rulings file: empty, no R-n. OWED: queue job 440-genbound-b202612051534434047177.test (make test, niced via perfrun); verdict by queuewatch/monread, not awaited.
Open: the per-cell timeout form gives no RUN-FAIL text, only a divergence line (acceptable: still a scored failure).
