# u3fixd3 evidence (checkers.md U3 step 3d, REVISION 12.2)

Prototypes ran on a scratch `git archive` copy of lane/k182fix 987aaf1b2 with that commit's
`build/pcrec-harness`; libpcre2 10.46 is the oracle (`fz.py`'s `kit/oracle`, `oracle_all`).
Every compile ran under `scripts/boxlock run` + `scripts/watchdog`, nice 19.

- `needs_seed_grep.txt` — the classified grep of `pcrec_dfa_needs_seed` (r201 B-8: 23 hits).
- `mech_anchor_grep.txt` — `scripts/mech_anchor_grep.sh REPO 987aaf1b2` (r201 A-3).
- `scripts/` — `patch3.py` (3d-B block, landing, primed reseed, accept replay; `--retest
  replay|plain|class|none`, `--noreseed`), `patchD.py` (3d-D forced elision, `--keep-accept` /
  `--skip-accept`), `row3.sh`/`drill.sh` (F-5), `rowD.sh`/`drillD.sh` (F-6), `fz.py` (token fuzz
  vs the oracle, first / all), `fresh_fact.py` (the `s0-fresh` walk), `gen1.py`/`gen2.py`/`genD.py`
  and the row files `g1`-`g5.tsv`, `gD.tsv`; `drvM.c`, `one.sh` single-subject runner.
- `drillB/` — F-5 raw rows (`g*.out`) and `sumB.txt` (per shape x landing; `~oa` = a run-pinned
  model on a row with `RX_REQ_RUN "none"`, outside the row's applicability).
- `drillD/` — F-6 raw rows (`gD.out`) and `sumD.txt`.
