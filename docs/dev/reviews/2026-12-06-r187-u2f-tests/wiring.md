# r187 u2f-tests critic: wiring

## Findings

### WIRE-1 (CONFIRMED, maintenance) `test-checkers-d27` is missing from the Makefile `.PHONY:` list its sibling is on
Makefile:2409-2431 `.PHONY: all test ... test-subst test-subst-d27 test-shard ...` names test-subst-d27 and test-alloc
(2429) but NOT test-checkers-d27 (`grep -n test-checkers-d27 Makefile` -> 473 (TEST_SECTIONS), 2296, 2297 only). Repro:
`touch test-checkers-d27` in the repo root makes `make test-checkers-d27` print "is up to date" and run nothing; as a
TEST_SECTIONS prerequisite it is silently skipped the same way. Fix: add to .PHONY (one token). Effort: 1 line.
Blast: any stray file of that name (the CI shard runs `make test-shard`, which names it as a target).

### WIRE-2 (CONFIRMED by reading, design/R5-Q1) SKIP probe checks only that libpcre2-8.so.0 loads, not its version
run_checkers_d27.sh:27 probes `ctypes.CDLL("libpcre2-8.so.0")`; gen.py:4 says it "needs 10.46" and lib.py has no
version check (pcre2_config_8 is declared at lib.py:18 and never called). A stranger with Ubuntu/macOS libpcre2 10.42
(the registry runner itself notes macOS ships 10.42, run_registry_tests.sh:279) passes the probe, then runs ~140k cells
against the wrong oracle; any answer or diagnostic that moved between 10.42 and 10.46 turns the section RED on a clean
clone, which R5-Q1 ("a stranger's make must not fail on a newer gcc's new opinion") and the sibling PC-3 shape (which
version-tags its expectations) say it must not. Not run here (only 10.46 on this box), so SUSPECTED for the red part;
CONFIRMED that no version is read anywhere in tests/checkers_d27. Fix: read PCRE2_CONFIG_VERSION in the probe; SKIP
loudly (or mark "oracle differs") when != 10.46. Effort: ~5 lines.

### WIRE-3 (CONFIRMED, design) documented hand-run overwrites two COMMITTED files and can scratch in /tmp
CLAUDE.md "By hand: gen.py build -j 8" -> default OUT = HERE (gen.py:20). findings.tsv and summary.txt are committed
(git ls-files), only cells.tsv is in .gitignore:88 -> a documented hand-run dirties the working tree (tracked files
rewritten; "the last hand run's record" is what CLAUDE.md says they are, so by design, but nothing guards a hand run
from a different libpcre2 or a failing build overwriting the record). Separately SCR (gen.py:25) defaults to the
hard-coded `/var/tmp/pcrec-pcrec/scratch/u2fd27`; for any other user/box it is absent, so `tempfile.mkdtemp()` falls to
$TMPDIR else /tmp (the RAM tmpfs the MANDATE forbids) with PCREC_TMPDIR/TMPDIR unset. Under make the wrapper sets
U2F_SCRATCH, so only the hand-run is affected. Fix: default SCR from PCREC_TMPDIR/scripts/tmpdir.sh, and OUT from the
temp root (or require --out) so the committed record is rewritten only by a deliberate flag. Effort: ~6 lines.

### WIRE-4 (CONFIRMED, answer/loudness) any uncaught exception in gen.py ends as a bare traceback; the wrapper then mislabels it "cells not holding"; WORK leaks
Repro: plant (wiring/plant_nofile; wrap.sh exits 3 writing nothing when the -o file ends in p1h.c), `kit/run_gen.sh OUT
plant --only P1 -j 4` -> `FileNotFoundError ... p1h.c` traceback from gen.py:202 (p1_rows), exit 1, NO findings.tsv /
summary.txt written, `OUT/work/runXXXX` left behind (shutil.rmtree is the last line of main(), no try/finally;
gen.py:333). Under make, run_checkers_d27.sh:44-46 then prints "FAIL ... gen.py exit 1 (1 = cells not holding; 124 = wall
bound)" and, because findings.tsv is absent, nothing else: a crash is indistinguishable from a real finding and the
reader sees no unit name except the python stack. The rc=1 collision is the cause: gen.py uses exit 1 both for "N cells
not holding" and for an uncaught exception. p1_rows (gen.py:195-200) also ignores both compiles' return codes, so a
crashing harness surfaces only as this FileNotFoundError. Same class: run_subjects (lib.py:107) and the gcc call
(lib.py:79) and facts_of (gen.py:148) and p1_rows' two subprocess.run calls have `timeout=` but NO except
TimeoutExpired (only the pcrec-harness call in compile_case is guarded), so a hung matcher/gcc/facts call is a traceback
too (see WIRE-5 for the pool). Fix: wrap main in try/finally for WORK cleanup, catch around run_case with the unit
(promise, pattern) in the message, exit 2 for harness error vs 1 for findings; wrapper maps 2 to "FAIL: gen.py crashed". Effort: ~20 lines.
Blast: only on a broken build or box, but then the diagnostic is the whole product of this check.

### WIRE-5 (CONFIRMED, answer/wiring) tests/checkers_d27/run_checkers_d27.sh is in NEITHER tests/lib/san_scripts.txt NOR san_excluded.txt: test-codegen [TT-9] goes red
tests/codegen/run_codegen_tests.sh:3606-3652 (tt9_audit) requires every `find tests -name 'run_*.sh'` to be in the
sanitizer manifest XOR in san_excluded.txt with a reason. I replayed the audit's own predicate read-only on the review
tree: `grep -qxF tests/checkers_d27/run_checkers_d27.sh tests/lib/san_scripts.txt` -> not found; the awk over
san_excluded.txt -> not found; so tt9_audit prints `UNLISTED tests/checkers_d27/run_checkers_d27.sh` and `make
test-codegen` (a TEST_SECTIONS member, and in CI) fails on the branch. The sibling is covered: san_excluded.txt:133-134
`tests/subst/d27/run_all.sh` / `tests/subst/run_d27.sh  NO-C-RUN` (and :144-145 the memfn D27 wrappers). The right row is
DEFER-PLAIN (gen.py compiles every matcher with plain gcc -O1 -w, no GENCFLAGS, lib.py:78) or NO-C-RUN is wrong here.
Not run (no make). Effort: 1 line. Blast: the whole branch's `make test` and CI go red at test-codegen. The lane's
diff touches nothing under tests/lib (git diff 1087f49cc 08cc6ed53 -- tests/lib is empty).

### WIRE-6 (CONFIRMED, answer/loudness) a missing-population: a build whose default-mode compile dies loses half the cells and the section stays GREEN; no cell-count floor
Repro: plant_crashdef (wrap.sh: `pcrec-harness` without --harness=product prints "pcrec: crash" and exits 139), `kit/run_gen.sh
OUT plant_crashdef --only P2 -j 8`: baseline P2 = 40202 cells, 0 not holding; plant = 20324 cells, 32 not holding, and
promise `P2/P3` stays 0 not holding (34438 -> 17410 cells). Cause: gen.py:101-123 `want` for default-mode engine cells is
`?`/None in 665 of 1779 engine cells (full baseline f1), and `if refused and want in ("?", None)` only sets a NOTE;
`holds` stays Y, then `if refused ...: continue` (gen.py:127) skips every answer cell of that compile. So a refusal,
a crash (rc 139), a compile TIMEOUT (rc 124, "timeout") or a GCC FAIL (rc 99) in default mode is a PASS and drops the
cell's answers unseen. Hang repro: plant_hang (wrap.sh `exec sleep 1000` on pattern `(?<=ab)c`): lever cell reds
(`refuse err=timeout`, 1 not holding) but the default-mode twin is `holds Y, note "refused where nothing promises it:
timeout"` (cells.tsv). Fix: (1) a refusal in a `?` cell passes only if libpcre2 ALSO refuses or the diagnostic is a
pcrec refusal (rc 1 with an offset); rc 124/99/signal exits are always N; (2) a floor on cells per promise (the committed
summary.txt is the natural source) so a vanished population is red (learnings §3, K35 "populations nobody counts").
Effort: ~15 lines. Blast: the check's whole default-mode half.

### WIRE-7 (CONFIRMED by reading + one plant, speed/design) a hung or slow unit is bounded only by 3600 s, the pool does not stop on the first exception
Bounds: compile_case timeout 180 s per pcrec call and again per gcc call (lib.py:55,79), run_subjects 300 s, P9 300 s
(gen.py:229), facts_of 60 s, P1 120 s. With 871 cases x 2 modes x 180 s / 16 workers the worst case for a harness that
hangs on every pattern is ~5800 s, so the real ceiling is the 3600 s wall (run_checkers_d27.sh:19): a regression that
hangs the harness costs one hour of the CI shard / `make test` (vs ~1 min), and the only output is "gen.py exit 124".
Measured: one hung pattern in P6 (plant_hang) took 360 s wall for a 1.4 s subset (two sequential 180 s timeouts in one
worker, lever then default). With watchdog 20 s (`CHECKERS_D27_WALL=20 PCREC_BUILD=plant_hang run_checkers_d27.sh`) the
run printed `FAIL ... gen.py exit 124 (... wall bound 20 s)`, rc=1, removed $OUT, left no stray process (GNU timeout
kills the group; HELD). Pool: `with ThreadPoolExecutor ... f.result()` (gen.py:303-308) re-raises the first worker
exception but __exit__ waits for every queued future (no cancel_futures), so a crashing unit does not fail promptly
under a 140k-cell load; the exception names no case. Fix: try/except per run_case that returns a failing row naming
(promise, pattern, mode) and `cancel_futures=True` on abort; a per-promise wall budget instead of per-call. Effort: ~15 lines.

### WIRE-8 (CONFIRMED, doc) docs/testing.md points at a lane report for the one fact the section is judged by
docs/testing.md:1319 "Measured runtime: see docs/dev/lanes/u2fwire_report.md" -- lane reports are pruned (this tree has
it deleted) and the ruling quoted "~1-4 min" appears only in the Makefile comment. No measured figure, no PROCS
sensitivity, no statement of the SKIP shape beyond "SKIPS LOUDLY". My measure on this box under load 12-17, 16 cores:
-j 8 36 s wall (f1, f2 both), -j 4 70 s wall, 217 s user + 61 s sys CPU (~280 CPU-s). Put these in the section.

### WIRE-9 (CONFIRMED, speed/maintenance) CI shard weight 30 s is an ESTIMATE that is ~3x low for a 4-vCPU runner
cloud_test_shards.tsv:102 weight 30 = "21 s wall at 16 workers x1.5". The work is ~280 CPU-s (WIRE-8), so on a 4-core runner
wall is ~70-90 s. Shard 9 total is ~515 s of measured sections, so it is not the long pole (1146 s test-memfn-g2); the
row is honestly flagged ESTIMATE and header line 7 lists it as unmeasured. Minor: set 90 until a CI run records it.

### WIRE-10 (CONFIRMED, doc/nit) the make section writes `tests/checkers_d27/__pycache__/` into the source tree
gen.py imports lib and cases from its own directory (`sys.path.insert(0, HERE)`), `python3 -I` does not stop bytecode
writes, run_checkers_d27.sh does not export PYTHONDONTWRITEBYTECODE; after my runs the directory holds
`cases.cpython-314.pyc`, `lib.cpython-314.pyc` (git-ignored by .gitignore:28, so `git status` stays clean).
docs/testing.md ("writes only under the temp root") and CLAUDE.md ("source tree untouched") are therefore not literally
true, and a read-only checkout would get a silent import-time write attempt (harmless, python swallows it). Fix:
`export PYTHONDONTWRITEBYTECODE=1` in the wrapper. Effort: 1 line.

### STANDING QUESTIONS
Sibling of a family? YES: tests/subst/d27 (run_d27.sh), tests/memfn/d27_region + d27_frame, and this one are all "D27
blinded spec-first corpus -> one make section -> own runner". Each re-invents: libpcre2 probe/SKIP, wall bound,
PROCS, scratch/out dir under the temp root, summary + findings, and (here) none has the cell-count floor or the exit-code
split (findings=1 vs harness error). The sibling shapes already diverge (subst/d27 is NO-C-RUN under TT-9; this one
forgot the row, WIRE-5).
GENERAL FORM: one `tests/lib/d27_run.sh` (probe oracle incl. VERSION -> loud SKIP; OUT under $PCREC_TMPDIR with trap
cleanup; TIMEOUT_BIN wall; PYTHONDONTWRITEBYTECODE; exit-code map 0 ok / 1 findings / 2 harness-error; per-promise
cell-count floor read from a committed floors.tsv; tail of findings) that each corpus wrapper sources, plus one
`(promise, unit)`-naming exception wrapper in the python side (a tiny tests/lib/d27_pool.py: run_units(fn, units, jobs) that
names the unit on error, cancels on first fatal, and reports a timeout as a failing row).
UNLOCKS (triggers): (1) the cell-count floor makes a vanished population red for every D27 corpus: trigger = the next D27
corpus is wired (the 4th) or any D27 corpus is re-cut; (2) the oracle-version SKIP: trigger = the first stranger/CI image
with libpcre2 != 10.46 (macOS system 10.42 is already known); (3) one TT-9 class entry "D27-CORPUS" so a new corpus cannot
forget its san row (WIRE-5): trigger = the same 4th corpus; (4) the P1/P8/P9 serial tails fold into the same unit pool
when the full run exceeds ~60 s at PROCS (today the tails are ~11 s of 36 s at -j 8, so NOT yet).


## PROBED-AND-HELD

- Determinism: `--only P6` 1442 cells at -j 1 vs -j 8 vs -j 8 again: cells.tsv byte-identical (3 runs). Full run (140299 cells)
  -j 8 twice and -j 4 once: all three cells.tsv byte-identical (f1/f2/f3). Wall 36 s at -j 8, 70 s at -j 4 (box load 12-17).
- Pool sized: PROCS from tests/lib/procs_default.sh (nproc); work units are the 871 cases (independent); serial tails
  P8 (~3 s), P1 (~8 s incl. P1x), P9 pool-parallel compile phase (~6.5 s); no long serial part at current size.
- CI shard: `tests/ci/check_shards.sh <TEST_SECTIONS from the Makefile>` -> "88 sections in exactly one of 18 shards,
  checks passed" (writes nothing outside PCREC_TMPDIR; I read it first). The row has all six columns, weight positive.
- Wall bound: `CHECKERS_D27_WALL=20` with a hanging plant -> rc 1 `gen.py exit 124 (... wall bound 20 s)`, $OUT removed,
  no stray `sleep` or gen.py process left (checked with ps). EXIT trap removes OUT on the make path (HELD).
- Make-path writes: OUT = mktemp under $TMPDIR (tmpdir.sh sets TMPDIR to the temp root even if unset), U2F_SCRATCH inside it;
  only __pycache__ escapes (WIRE-10). `.gitignore` covers cells.tsv. `make` target in TEST_SECTIONS (Makefile:473) with the
  trailer touch like the sibling; missing binaries fail loud (`FAIL: ... missing (run make first)`).
- SKIP shape (read; libpcre2 cannot be hidden on this box): stderr `SKIP:` twice + stdout `0 cells checked (oracle:
  unavailable)`, exit 0 (see WIRE-2 for the version gap).
- Docs: tests/CLAUDE.md line 68 and tests/checkers_d27/CLAUDE.md describe the files and run shapes correctly apart from
  the "source tree untouched" claim (WIRE-10) and the hand-run record overwrite (WIRE-3).
- Crash of a lever-mode compile: red with the unit named (cell row: promise, pattern, `refuse err=timeout` / exit text).

## End
CRITIC COMPLETE
