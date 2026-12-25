# charspan_evidence

What the report `../charspan_report.md` cites. Programs are built in `/var/tmp/pcrec-pcrec/scratch/charspan/`.

- `cs.py`: the generator (parser, character kinds, machines, class tests, fronts). `drv.c`: counts, times, answers. `main_drv.c.txt`: the driver of main's prototype.
- Point 1: `one.py` builds and counts, `one_counts.tsv` (first texts), `texts2.py` and `two_counts.tsv` (random letters, one natural text), `tab.py`, `pair.py`, `pair2.py` read them.
- Point 2: `cases.py`, `cases.txt`, `cases_sum.py`; `plant.py`, `plant.txt`: the planted fault.
- Point 3: `growth.py`, `growth.txt`.
- Point 4: `front_rows.sh`, `front_rows.txt` (today's start rows, from a trace build); `behind.py`, `behind.txt` (the form behind them); `sim.py`, `sim.tsv`, `sim_sum.py`, `sim_sum.txt` (the tables walked over 1408 patterns); `measure.py`, `measure.tsv`, `pick.py`, `pick.txt` (the pick against the best form).
- Times, queued: `time.py DIR` (DIR = a fresh build by `one.py` and its texts), `time_sum.py`, `time.tsv` (the run read in the report).
- Memory checks: `asan_pcrec.c` (today, vm, trial: `usage` in its header), `asan_forms.c` and `asan_forms.sh` (the study forms).
