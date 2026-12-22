# studies/dfa_cost/ — where a table DFA slows down, and the options that shrink it

[DFA-WIDE-STATES] / D213 (lane dfacost, 2026-12-21; study only, nothing under `src/`). Report: `docs/dev/lanes/dfacost_report.md`. Numbers are from a Ryzen 7 7700X (32 KB / 1 MB / 32 MB caches).

- `RULE.md` — the frozen rule: what counts as a stutter, knee or slope, which predictor wins, what says "no useful single limit". Committed before any timing.
- `machines.py` — builds the ordinary machines (tables read out of emitted C, or `&` products pcrec cannot emit yet) and the seeded subjects.
- `walk.c` — the emitted per-byte loop over nine table forms and five state orders: check, trace (touched lines + cache simulation), short, count, time; the synthetic series; k machines in lockstep.
- `emitcheck.c`, `check.py` — answers against the emitted matchers, against the definition by brute force, and the plants.
- `sweep.sh` — trace / short / count over every point. `analyze.py` — applies RULE.md to the outputs.
- `caps.py` — which default limit binds first (emitted size, states, cells) on word lists and `[ab]*a[ab]{n}`.
- `time.sh`, `job.sh`, `time_rows.expected` — the wall-time run and its box-queue job (queued by the manager).
- `timed.py` — what `analyze.py` leaves out of the timed run: exact doublings, cold calls under rule 6, option scores, lockstep.
- `lift.py`, `census_limits.py` — span_row.md's size census counted past 32,000 states, and re-scored under each candidate `&` limit.
- `r279_mine.py`, `r279_more.py`, `r279_srch.py` — review r279's own analysis, re-scores and searched JSON machines (the critic's scripts, paths changed); `r279_ships.py` — the timed figures of the machines today's limits let through. The first two and the last need `TRACE=` a `sweep.sh trace` output.
- `results/` — the committed outputs the report quotes: `time_all.tsv.gz` (the timed run, 9 launches, 2026-12-22), `analysis_timed.txt` (the verdict), `timed_extra.txt`, `census_lift.txt`, `census_limits.txt`; `analysis_predicted.txt` is the simulation, `smoke_ROUGH.txt` one launch on a loaded box, not evidence; `r279_more.out`, `r279_ships.txt`, `r279_model.txt` (span_row.md's model on the examples), `r279_machines.txt` (searched JSON sizes, object sizes).

Run: `gcc -O2 -o walk walk.c`; `machines.py build/pcrec M`; `sweep.sh trace ./walk M > trace.tsv`; `analyze.py M trace.tsv count.tsv`.
