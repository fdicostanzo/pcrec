# sweeppar — [SWEEP-SELFTEST-PAR]

## Summary

`scripts/tests/emit_sweep.py.test` now runs its sweeps in a bounded pool and
finishes well inside the 600 s bound of `make testscripts`.

| run | wall | PASS / FAIL |
|---|---|---|
| original test, unmodified (load ~14-16) | 999 s | 38 / 0 |
| pool, start load 7 (mostly our own run afterwards) | 207 s | 38 / 0 |
| pool, load 10 to 25 | 299 s | 38 / 0 |
| pool through `scripts/Makefile`, load 27 to 31 (serial control running too) | about 270 s | 38 / 0 |
| serial mode, new test | 1325 s | 38 / 0 |

No run was on an idle box; other lanes were compiling throughout.

Where the time goes (original, serial): the three manifest sweeps and the tally
sweep take about 3 s together. The rest is 19 full composition sweeps of 32 to
100 s each. The `-fmemfn-simd=x86-64` and `-fcomments` arms are the slowest
(79 to 100 s), then the other arms (32 to 79 s).

Duplicate computation: yes. A clean composition run and its floor plants
compute the same full-corpus result and differ only in the floor compared at
the end. There are 6 distinct computations (vm, scan-edge, plain, utf8, simd,
comments) and the other sweeps are floor plants repeating five of them. Not
reused: `emit_sweep.py` has no way to judge floors against saved results, and
adding one would change what it checks.

## Change

- Pool: at most 6 sweeps at once, each `--jobs 4`, so 6 x 4 = 24 worker
  processes at most (the box has 16 threads).
- Every sweep is queued, the pool drains, then the assertions run in the old
  file order, so PASS/FAIL wording and order are unchanged.
- Each sweep has its own `$T/s/NAME/` (out, log, plant copy).
- Queue order is slowest first (simd, comments), which shortens the tail.
- A sweep that times out (300 s each, as before), is signalled, crashes or
  raises fails the test at once as `sweep NAME died or timed out: rc=N`, and
  the other running sweeps are stopped with `scripts/safekill`.
- A `sweep NAME: N s` line is printed as each one ends. The longest seen was
  148 s, about half its bound. A much more loaded box could reach the bound.
- The opt-in variant block is unchanged. No arm, plant or assertion removed.
- `scripts/tests/CLAUDE.md` entry and the plan row status line updated; the row
  is left `not-started` (a Backlog row cannot read `started`) and not closed.

## Serial control

`EMIT_SWEEP_TEST_SERIAL=1` sets the pool to 1. Sorted PASS lines of the serial
run, the pool run and the original test are identical (38 each, no FAIL).

Planted failures, in scratch copies of the tree's `scripts/`:

- `-fcomments` producing floor raised by one: the pool run exits 1 with
  `FAIL: -fcomments composition rc=1: COMPOSITION PRODUCING FLOOR VIOLATION: 40 < 41`
  and `FAIL: plant -fcomments producing floor +1` (36 passed, 2 failed).
- The `-fmemfn-simd=x86-64` sweeps forced to exit 7: the test fails after 2 s
  with `FAIL: sweep clean-fmemfn-simd=x86-64 died or timed out: rc=7`.

An outer `timeout 20` on the whole test left no sweep processes behind.

## Checks

- The test itself, pool and serial: 38 passed, 0 failed.
- `make -C scripts tests/emit_sweep.py.testreport`: rc 0.
- `make -s test-plan-lint`: rc 0.
- `scripts/check_claudemd_size.sh --all`: all files within limits.
- Not run: the opt-in variant block; a run on the Mac.

## STATE AT HANDOFF

OWED: none

Committed on `lane/sweeppar`, not pushed, not merged. Rulings
file read before commit: empty, no entry applied. Logs are under
`/var/tmp/pcrec-pcrec/scratch/sweeppar/`.
