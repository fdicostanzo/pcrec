# docs/dev/lanes/predblow1_evidence/ — state-growth census (lane predblow1, 2026-11-30)

Evidence for docs/dev/lanes/predblow1_report.md: where the automaton's state count
explodes, and which rewrites steer away. MEASUREMENT, not product; nothing here is
built or run by `make`.

## Files

- `growth.py` — the census driver. Imports read-only the graph-form prototype
  (`../predgraph1_evidence/pgraph.py`) and the tagged-DFA spike
  (`studies/dfacap_spike/tdfa.py`); runs libpcre2 through pgraph's P2Pat
  (`studies/andspike/p2cb.py`) and the MAIN tree's `build/pcrec` (read-only, one
  pattern per run, under `scripts/watchdog`). Families at doubling sizes; checks
  PREMISE, MIN-LANG, MIN-INDEP, LANG, CLASS, THEORY, LAZY, STEER, and a SABOTAGE
  matrix (seven plants via `GROWTH_SABOTAGE=`). Last line `RESULT: PASS|FAIL`,
  exit non-zero iff FAIL. `quick` = smaller sizes.
- `growth.out` — the committed full run's output.
- `realcensus.py` — every distinct (pattern, encoding, -i) block of tests/**/*.rxt
  compiled once by the main tree's `build/pcrec --no-captures`; per artifact the
  engine, its why stamp and each TABLE machine's state count (a lower bound: a
  computed-goto machine has no table).
- `realcensus.tsv`, `realcensus.out` — its per-pattern rows and summary.

Run: `python3 -I -B growth.py > growth.out`;
`python3 -I -B realcensus.py realcensus.tsv 8 > realcensus.out`.
Scratch: `$PCREC_TMPDIR/scratch/predblow1/`.
