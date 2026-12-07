# tests/checkers_d27 — the D27 blinded spec-first cells for [CHECKERS]

~140k cells over the caller-visible promises of `docs/design/checkers_d27_extract.md` (P1..P12, R, S1): answers
against libpcre2, the engine chosen under the lever and the default, refusals with their pattern offsets, the
emitted-size and state caps (P9), the earliest-node naming (P10), `never_matches` facts (P8). `make test` section
`test-checkers-d27`.

## Files
- **cases.py** — the cell definitions (the blinded author's expectations). **lib.py** — machinery: libpcre2 via ctypes
  (`libpcre2-8.so.0`), compile/run helpers; no knowledge of pcrec internals. **gen.py** — generator + runner; exit 0
  iff every cell holds. **run_checkers_d27.sh** — the make section's wrapper (loud SKIP without libpcre2, wall bound,
  findings on failure). **findings.tsv / summary.txt** — the last hand run's record (committed). **cells.tsv** — 7.9 MB,
  gitignored.

## Run
- `make test-checkers-d27` (PROCS workers, default the box's core count; output under the temp root, source tree untouched).
- By hand: `python3 tests/checkers_d27/gen.py build -j 8 [--out DIR] [--only P9]` (default output: beside gen.py).

## Provenance (D27)
Written by a blinded author (lanes u2fd27, u2fd27b) working in a cell with no `src/`/`tests/`, from the design extract
alone. Expectations change ONLY via a re-cut extract (lane u2fcut) and a blinded re-derivation. NEVER edit a case to
match the compiler: a failing cell is a finding about the compiler (or the extract), not about the test.
