# k187b report: emit_sweep collects failed cells and ends RED (K187 follow-up, R1)

## Summary

K187's second half is done. In `scripts/emit_sweep.py` a `CompileFailure` (from the ONE classifier
`compile_verdict`) is now COLLECTED per cell, not raised: the sweep finishes, the failed cell is dropped from the
comparison (it reads neither "refused" nor identical, and is never an asymmetric row or a mover), and the run ends RED
(`emit_sweep: DONE rc=1`) with a trailer `emit_sweep: FAILED CELLS (n)` naming every cell as
`stream, arm, side, cause, pattern` (cause: `timeout` / `signal N` / `sanitizer` / `bare exit N`). The kit sites
(simd_floor_check, g1_span_vector, libc_census, span_pins, cards.py) are as built (raise).

SIBLING SITES FIXED under K187 (R2: no separate K entry; [BSWEEP] IS emit_sweep.py): the streams c-default, c-vm,
emit-ir-vm, facts, emit-ir-auto (every arm), stderr, composition, the `--arms` pairs, the `--trace` pairs, and the
`--data` census (argv cells and composition). Before the change the `(False, None)` timeout-neutral shape was the
defect; the previous lane made the classifier raise, which aborted the whole sweep at the first bad cell (premise
drilled below).

For main to file (R3: known_issues.md is main's; I reverted the previous lane's FIXED edit, restoring the 7e62eefe3
text): "K187 -- FIXED (2026-12-15, lanes k187fix + k187b: one classifier `compile_verdict` in scripts/emit_sweep.py;
kit sites raise; emit_sweep collects failed cells per stream and ends RED naming them; drills
tests/memfn/compile_class_selftest.py run + run_sweep)".

## Collect-and-red in emit_sweep

- `compile_failure(rc, err, what)` builds the exception with `.cause`; `cell_compile(fn, stream, arm, side, pattern, ...)`
  runs one compile of a cell, collects a failure (`note_failure`) and raises the internal `CellFailed`; each cell loop
  catches it and drops the cell. `FAILED_CELLS` / `EXPECTED_CELLS` are lock-guarded module lists (the pool is threaded).
- argv streams: `argv_stream_task` returns a row tagged `failed`/`expected` (15th slot); `merge_argv_stream` counts it
  in `StreamResult.failed` only (not both_ok, both_refuse, asymmetric, tags, hashes); `report_stream` prints
  FAILED CELLS and returns not-ok. Census compiles (facts census_fn) are cells too.
- composition: `composition_task` returns verdict `failed`/`expected`; `merge_composition` counts it apart.
- arms: `compile_pair` returns None for a failed pair; the pair (and, for a failed base, its arms) is dropped.
  The control-pattern compile in `target_fixed_text` and the `--data analysis` probe still raise (infrastructure, not a
  corpus cell: a traceback and rc=1 is loud).
- trace: a failed cell writes no trace rows and no hash compare. `--data`: failed argv/composition cells skipped.
- `completion_trailer` (every ending, all `sys.exit` paths, including variants/arms/trace/data) prints the trailer and
  forces rc=1 when any unexpected cell failed, even if the comparison itself passed.
- ALLOWLIST: `EXPECTED_FAILURES = {(stream or "*", pattern text): reason}` (bytes patterns key by `repr`, e.g.
  `"b'SLEEPa'"`). A hit is not compared, prints `EXPECTED ... (reason)`, and does not red. It is EMPTY: no corpus row
  crashed or timed out in any run I made (limit-40 sweep, the selftests, simdfloor, stamps). A full-corpus run is on
  main's Linux legs; if it names a row, add it there with the evidence.
- Callers (grep `emit_sweep` over Makefile, tests, scripts, memfn): (a) subprocess callers of the CLI read the exit
  status: `tests/axes/run_arm_floors.sh` (rc, its grep `FAIL` also prints the FAILED CELLS lines), `tests/findings/
  run_findings_tests.sh` section 13 (`--data analysis`, rc; its negative control greps `UNEXPECTED MOVER`, unaffected),
  `scripts/tests/emit_sweep.py.test`, mech arm `emitsweep`; the trailer `emit_sweep: DONE rc=N` that
  scripts/verdict/watchrun/boxqueue parse is unchanged in form (rc now 1 when cells failed). None parses a count that
  the new lines disturb. (b) import callers keep the RAISING entries and are unchanged (loud): cards.py,
  stamp_mover_census, span_vector_identity, c_pert, memfn_arm, cls_identity, compile_time_census, memgate,
  d3_floor, rank_check and the corpus-enumeration-only importers (check_admitted/check_lever/landing_census, lookaround
  census, opt_werror_sweep).
- Parallelism (reviewed, not changed): one `ThreadPoolExecutor`/`run_pooled` pool across every stream (`--jobs`, default
  `min(8, os.cpu_count())`; composition capped by `--comp-jobs`, default `min(jobs, 6)`), the arms/trace/data paths use
  the same `--jobs` with `ex.map` (task-order merge). So a pool exists and `--jobs 1` is the serial control. Gap against
  the owner rule "a pool sized to nproc": the default caps at 8, not nproc. Control run: `--limit 40 --jobs 1` vs
  `--jobs 8` print byte-identical output (modulo the elapsed line). Raising the default is a one-line change I did not
  make (it moves contention figures the composition cap was measured against, bsweep_report S1.4); main's call.

## Drills

`tests/memfn/compile_class_selftest.py` `run_sweep` (also run by `make test-memfn-simdfloor`), stub binary steered by
the pattern text, through the real CLI over every argv stream (c-default, c-vm, emit-ir-vm, facts, emit-ir-auto,
stderr) and through `composition_task`:
- PREMISE (on tip d786f4953, a `git archive` extract): a stub that sleeps past `--timeout 2` on one pattern makes the
  sweep abort with a `CompileFailure` traceback at that cell. After the change: it finishes, 9 cells named
  (`cause=timeout`), `DONE rc=1`.
- timeout, SIGKILL (signal 9), SIGSEGV (signal 11), sanitizer, bare exit 2: each named per stream with the right cause;
  the population line still prints (the sweep finished); no asymmetric row and no mover.
- composition: the same five kinds give verdict `failed` and a named cell.
- a real refusal (`pcrec: ...`, exit 1) stays a refusal (both_refuse=1); a clean sweep ends rc=0 with no trailer.
- allowlist: an EXPECTED_FAILURES row is named EXPECTED and does not red; an unlisted row still fails.
- `facts` stream: covered in the six argv streams above. The classifier-level drills of the earlier lane (26 rows) still pass.

## Validation

Mac (aarch64, gcc-16, lock held `owner k187b`), tip = the commit named below:
- `make CC=gcc-16` clean; `make CC=gcc-16 strict` green.
- compile_class_selftest `--pcrec build/pcrec`: 0 failed (65 ok rows incl. run_sweep).
- `make test-memfn-simdfloor`: 37593 checks, 0 failed. `make test-memfn-stamps`: 39 checks, 0 failed.
- `cards.py c6selftest` at tip AND at base 7e62eefe3 (extract, own build): both end identically (exit 1, the same
  traceback at `cmd_c6selftest`, "the re-time pool of t0 on V repeats a first-pass exe ... REFUSED", clang errors from
  the x86 plant); diff of the two logs is only line numbers/paths. PRE-EXISTING on the Mac, not from this change.
- `cards.py selftest`: 222 checks, 0 failed (rc 0).
- `scripts/tests/emit_sweep.py.test` at tip: 37 passed, 1 failed (`arm control expectations: got 'False True True True'`).
  That check calls `target_expects_text(armv8-a)` on the host's level table; the same call returns the same value at
  base 7e62eefe3 (verified by running the snippet on both trees), so it is host-dependent (Mac arm64 has an arm level),
  pre-existing, and untouched by this change. The base run of the whole .test exceeded 550 s so it is not a like-for-like tally.
- One bounded sweep: `emit_sweep.py --ref-bin build/pcrec --bin build/pcrec --no-self-check --limit 40` rc=0 at
  `--jobs 1` and `--jobs 8`, identical output.

## Linux legs

For main to queue (run from the repo root of the lane tip merged; `make` builds first). Each is the make target or
script line; dry-run on this layout (`make -n`) resolves each of the make targets; nothing queued.
1. `make test-codegen`
2. `make test-axes`   (ends with tests/axes/run_arm_floors.sh: emit_sweep `--arms start`, the one that reads the sweep's rc)
3. `make test-recursion-identity`   (battery stage `recidentity`)
4. `make memgate`
5. `make test-memfn-d3floor`
6. `make test-memfn-simdfloor test-memfn-stamps`   (the drill + libc_census change; x86 plants)
7. `python3 -I memfn/tests/span_forms/cards.py selftest`
8. `python3 -I memfn/tests/span_forms/cards.py c6selftest $PCREC_TMPDIR/scratch/k187b/c6` (x86; expected to pass there)
9. `bash scripts/tests/emit_sweep.py.test`   (expect 38/38 on Linux; the arm-control line is the Mac host issue)
10. one full-corpus sweep to find any row that must be allowlisted:
    `python3 -I scripts/emit_sweep.py --ref-bin build/pcrec --bin build/pcrec --no-self-check --streams c-default,c-vm,emit-ir,facts,emit-ir-auto,stderr,composition`
    Read the end: `emit_sweep: DONE rc=0` with no `FAILED CELLS`; a named cell = either a bug or an
    `EXPECTED_FAILURES` row with evidence.

## STATE AT HANDOFF

Last rulings entry applied: R3 (R1 and R2 applied; R3 reverted known_issues.md). Branch lane/k187b, work commit
9ae6501e7 on d786f4953, report committed after it. No src/, cli/, lib/, memfn/src edits; no abi; no sabotage ids used
(no mech row added: the drill covers "a timed-out cell reads neutral" through `make test-memfn-simdfloor`; a mech row
S4507 is available if main wants the matrix to carry it).

STATE: stopped (code, drills, docs, validation and report complete and committed)
OWED: none
