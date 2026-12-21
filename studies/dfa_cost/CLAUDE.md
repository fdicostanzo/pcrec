# studies/dfa_cost/ — where a table DFA slows down, and the options that shrink it

[DFA-WIDE-STATES] / D213 (lane dfacost, 2026-12-21; study only, nothing under `src/`). Report: `docs/dev/lanes/dfacost_report.md`. Numbers are from a Ryzen 7 7700X (32 KB / 1 MB / 32 MB caches).

- `RULE.md` — the frozen rule: what counts as a stutter, knee or slope, which predictor wins, what says "no useful single limit". Committed before any timing.
- `machines.py` — builds the ordinary machines (tables read out of emitted C, or `&` products pcrec cannot emit yet) and the seeded subjects.
- `walk.c` — the emitted per-byte loop over nine table forms and five state orders: check, trace (touched lines + cache simulation), short, count, time; the synthetic series; k machines in lockstep.
- `emitcheck.c`, `check.py` — answers against the emitted matchers, against the definition by brute force, and the plants.
- `sweep.sh` — trace / short / count over every point. `analyze.py` — applies RULE.md to the outputs.
- `time.sh`, `job.sh`, `time_rows.expected` — the wall-time run and its box-queue job (not queued by the lane; the owner's window).
- `results/` — the committed outputs the report quotes.

Run: `gcc -O2 -o walk walk.c`; `machines.py build/pcrec M`; `sweep.sh trace ./walk M > trace.tsv`; `analyze.py M trace.tsv count.tsv`.
