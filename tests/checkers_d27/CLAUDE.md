# tests/checkers_d27 — the D27 blinded spec-first cells for [CHECKERS]

~140k cells over the caller-visible promises of `docs/design/checkers/checkers_d27_extract.md` (P1..P12, R, S1): answers
against libpcre2, the engine chosen by default and under the deny (`-fno-long-lookaround-dfa`), refusals with their pattern offsets, the
emitted-size and state caps (P9: the cells-budget decline), the earliest-node naming (P10), `never_matches` facts (P8). `make test` section
`test-checkers-d27`.

## Files
- **cases.py** — the cell definitions (the blinded author's expectations). **lib.py** — machinery: libpcre2 via ctypes
  (`libpcre2-8.so.0`), compile/run helpers; no knowledge of pcrec internals. **gen.py** — generator + runner; exit 0
  iff every cell holds, no promise group is below its cell-count floor (the committed summary.txt) and no unit raised
  (exit 2 = harness error). **run_checkers_d27.sh** — the make section's wrapper (loud SKIP without libpcre2, wall bound,
  findings on failure). **findings.tsv / summary.txt** — the committed record AND the floor pin; rewritten only by `gen.py --record`. **cells.tsv** — 7.9 MB,
  gitignored.

## Run
- `make test-checkers-d27` (PROCS workers, default the box's core count; output under the temp root, source tree untouched).
- By hand: `python3 tests/checkers_d27/gen.py build -j 8 [--out DIR] [--only P9]` (default output: under the temp root, never beside gen.py).
- Re-pin the floor (after a deliberate cases.py change, from a full run with every cell holding): `python3 tests/checkers_d27/gen.py build -j 8 --record`, commit findings.tsv + summary.txt.
- Summary labels are grouping names, not always extract promise names: P3-neighbour and R-edge are the author's neighbours of
  P3 and R; P8 "info" rows are probes, not promises;  `(?<=^)a` (not hosted) is filed under P4 (r187 F16); P4/P12 and P11/P11-ok rows
  sit by pattern family, so read a cell's `expected` column, not its label, for what it promises.

## Provenance (D27)
Written by a blinded author (lanes u2fd27, u2fd27b) working in a cell with no `src/`/`tests/`, from the design extract
alone. Expectations change ONLY via a re-cut extract (lane u2fcut) and a blinded re-derivation. NEVER edit a case to
match the compiler: a failing cell is a finding about the compiler (or the extract), not about the test.
One ruled exception: D206 addendum 3 (manager, 2026-12-08) re-pinned the `dfa`-above-16,384-cells cells of P9/W3.6/W3.7/P11-ok
to the decline (`lev="declined"`, gen.py's P9 band `declined`), each with its measured cells in a comment.
A second (manager, 2026-12-27, D206 add. 3's form): 11 cells (P10: 9, W3.7: 2; four patterns with `^`/`\A` on some branches,
`CARET_SOME`) take `-fno-one-pass-caret`, expectations unchanged. The promise moved in the spec in the same change
(tuning.md 2.32 row 2, 2.64) and the switch keeps the old one, which they now test; the new default is held by
tests/codegen/run_codegen_tests.sh (engine) and tests/shown/anchored_starts (answers).
A third, granted by main 2026-12-30 (lane capu4d4, the same form): the P5 pattern `(a)(?<=ab)c` (`P5_NEVER`) takes `-fno-vm-free-search`,
expectation unchanged. It matches no subject, so the default (D208 section 6) makes it the empty DFA artifact.
Re-aimed (lane u3d27, 2026-12-13, blinded) to the lookaround DEFAULT FLIP: the `lever` arm is the DEFAULT arm and the old
default arm is the DENY arm (`-fno-long-lookaround-dfa`); case keys `dfl`/`den` (expected engine by default / under the
deny), `why_dfl`/`why_den`, per-arm `offs_default`/`offs_deny`/`msg_has_default`/`msg_has_deny`. A `dfl="dfa"` cell also
accepts the spec's cells-budget decline (limits.md 3.3.4a does not say which pattern crosses it), counted as AMBIG in
summary.txt. P9 bands: N >= 22 must decline; N <= 21 either. The D206-addendum-3 `declined` re-pins are superseded.
