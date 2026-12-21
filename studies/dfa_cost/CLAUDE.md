# studies/dfa_cost/ — where a table DFA slows down, and the options that shrink it

[DFA-WIDE-STATES] / D213 (lane dfacost, 2026-12-21; study only, nothing under `src/`). Report: `docs/dev/lanes/dfacost_report.md`. Numbers are from a Ryzen 7 7700X (32 KB / 1 MB / 32 MB caches).

- `RULE.md` — the frozen rule: what counts as a stutter, knee or slope, which predictor wins, what says "no useful single limit". Committed before any timing.
- `machines.py` — builds the ordinary machines (tables read out of emitted C, or `&` products pcrec cannot emit yet) and the seeded subjects.
- `walk.c` — the emitted per-byte loop over nine table forms and five state orders: check, trace (touched lines + cache simulation), short, count, time; the synthetic series; k machines in lockstep.
- `emitcheck.c`, `check.py` — answers against the emitted matchers, against the definition by brute force, and the plants.
- `sweep.sh` — trace / short / count over every point. `analyze.py` — applies RULE.md to the outputs.
- `caps.py` — which default limit binds first (emitted size, states, cells) on word lists and `[ab]*a[ab]{n}`.
- `time.sh`, `job.sh`, `time_rows.expected` — the wall-time run and its box-queue job (queued by the manager).
- `results/` — the committed outputs the report quotes; `smoke_ROUGH.txt` is one launch on a loaded box, not evidence.

Run: `gcc -O2 -o walk walk.c`; `machines.py build/pcrec M`; `sweep.sh trace ./walk M > trace.tsv`; `analyze.py M trace.tsv count.tsv`.
