# k187fix report: K187, a killed compile must not read as "refused"

## Summary

K187 is fixed at class level. "Refused" now means pcrec's own diagnostic (exit 1 plus a `pcrec: ` line on stderr,
docs/spec/cli.md section 3.1) and nothing else. A timeout, a signal kill, a crash, an exit with no diagnostic and a
sanitizer report are a FAILURE: the sweep raises `CompileFailure`, naming the pattern, the binary and how it died,
and the run goes red. Every site goes through ONE classifier, `compile_verdict` in scripts/emit_sweep.py.

## Class and sibling sites

Class: "a population entry that cannot fail" (docs/dev/learnings.md section 3): a non-zero exit stood in for
"refused". Premise drilled first (before the fix): a stub compiler `kill -9 $$` through `compile_stream_c` returned
`(False, None, '')` and a `sleep 30` stub under a 1 s timeout returned `(False, None, 'TIMEOUT')`, the same shape as
a real refusal. The brief placed the sites in memfn/tests/span_forms; the silent ones are in the sweep tooling the
cards and gates share (r224 MEASURE-4 names them). cards.py itself already raised on any non-zero exit (loud, but it
worded a crash "pcrec refused").

Grep: `git grep -n "ok = rc == 0" -- scripts/emit_sweep.py` = 3 (compile_stream_c, _ir, _facts; r224's count), plus
`git grep -n "returncode" -- tests/memfn` sites that compile with pcrec and drop a non-zero exit. Sites fixed, 10:
1-3 emit_sweep `compile_stream_c`, `compile_stream_ir`, `compile_stream_facts`; 4 `compile_stream_ir_auto` (rc
only checked for None; a kill read "refused" in `ir_auto_tags`); 5 `compile_stream_stderr` (`stderr_tags`
"refused-<engine>" for any rc); 6 `run_composition` (callers read rc != 0 as a refusal); 7 simd_floor_check.py `emit`
(r224's fourth copy; both-None skipped silently); 8 g1_span_vector.py `compile_c` ("fail" for any non-zero); 9
libc_census.py `emit_one` (None for any non-zero); 10 span_pins.py `render` (None for any non-zero); plus the
wording in cards.py `artifact`. Left alone on purpose: compiles of generated C by gcc/clang (a failed gcc is
already a loud "does not compile"), and `--emit-main` binaries' own exit vocabulary.

## Fix

`scripts/emit_sweep.py`: `compile_verdict(rc, err)` -> ok / refused / failure; `compile_ok` (the shared
(ok, out, tail) shape; raises `CompileFailure` on failure); `compile_failure_text`. The nine sites call it; none
re-implements the test. cards.py words a non-refusal "compile FAILED" (it already raised). c6_rule.md and
c6n_rule.md define "refused" in the prose above the fenced rule, so the rule sha is unmoved. known_issues.md K187
marked FIXED. No src/, cli/, lib/, memfn/src edits; no abi.

## Drills

`tests/memfn/compile_class_selftest.py` (runs standalone, and inside simd_floor_check.py so `make
test-memfn-simdfloor` carries it). Stub compilers through all three compile_stream_* entries: ok -> ok; real refusal
shape (`pcrec: requires module 'X'`, exit 1) -> refused; timeout, SIGKILL, SIGSEGV, exit 124, bare `exit 1` and an
ASan report -> FAILURE (raises). With the real build/pcrec: `(` -> refused, `a` -> compiles unchanged.
Result: 26 rows, 0 failed (standalone run, Mac, `--pcrec build/pcrec`).

## Validation

DONE: `make CC=gcc-16` clean; `make CC=gcc-16 strict` green ("whole tree compiles clean with -Werror -Wshadow");
`python3 -I tests/memfn/compile_class_selftest.py --pcrec build/pcrec` 0 failed (26 rows); every touched .py parses.
OWED (the Mac suite lock `worktrees/.mac-suite.lock` was held by `owner s3061fix` for the whole lane, so no heavy
run was taken): `make CC=gcc-16 test-memfn-simdfloor` (runs the drill and the simd_floor `emit` change),
`make CC=gcc-16 test-memfn-stamps` (libc_census.py change), and `python3 -I memfn/tests/span_forms/cards.py
selftest` (log started, unfinished at handoff: /var/tmp/pcrec-claude/scratch/k187fix/cardsself.log; read the last
line for its verdict). `cards.py c6selftest RUNDIR` fails on this Mac at an x86 `immintrin.h` include in a reach
plant (not reached through any changed code; not compared against a baseline run, so it is unverified whether it
is pre-existing). Linux legs owed to main: `make test-memfn-simdfloor test-memfn-stamps` and the cards selftests
on the Linux box (x86 plants).

## STATE AT HANDOFF

Branch lane/k187fix, fix commit 3ccf405bf on 7e62eefe3, report committed after it. Rulings file
docs/dev/lanes/k187fix_rulings.md was empty at every re-read (no entry applied). Owed items are listed under
Validation; nothing queued.

STATE: stopped (code, drill, docs and report are complete and committed; heavy validation blocked by the held Mac suite lock, not idled for)
OWED: test-memfn-simdfloor, test-memfn-stamps, cards.py selftest (Mac, under the lock); Linux legs listed under Validation
