# u3bdplan evidence (checkers.md U3 step 3d, REVISION 12.3: 3d-B and 3d-D on restart theory REVISION 2)

Tree: main 48a6e374d (3d-C and 3d-A landed, restart theory rev 2 merged), this lane's own `build/`.
Oracle: libpcre2 10.46 (`scripts/oracle.c`, `scripts/oracle_all.c`, u3fixd3's, built into
`$PCREC_TMPDIR/scratch/u3bdplan/kit/`). Scratch root: `$PCREC_TMPDIR/scratch/u3bdplan/`.

- `sites_today.md` — `python3 -I docs/design/checkers_model/restart/rssites.py <tree>` on this tree: 38 rows, VERDICT GREEN.
- `needs_seed_grep.txt` — `git grep -n pcrec_dfa_needs_seed -- src` (23 lines; the four reseed-guard readers at 8583, 8631, 10286, 14340).
- `cells_inline.tsv` — the six 3d-B bench cells (+ `lka-pos`): today's NEXT stamp -> the admission plant's, K, the fact (RUN inline).
- `drillB_inline/` — F-7's named witnesses (`gW.out`) and the red-on-defect control (`gF.out`, FORCE=1), RUN inline.
- `census_smoke_1in400.tsv` — C-1's 1-in-400 smoke sample (16 patterns), RUN inline.
- `scripts/`
  - `mkplant.sh TREE OUT` — the ADMISSION PLANT: a scratch `git archive` build with 3d-B's admission modelled (stamps only).
  - `census.py` — C-1 (three arms per distinct corpus pattern + the fact); queue job `200-u3bdplan-census`.
  - `fresh_fact2.py` — u3fixd3's `s0-fresh` walk reading today's pre-multiplied step (one line changed); validated: FAILS on c1, c2, w5; HOLDS on the controls.
  - `patch4.py` — u3fixd3's `patch3.py` with the primed reseed through 3d-A's emitted walk `rx_prime_fwd` (12.3's text).
  - `row4.sh`, `drill4.sh` — F-7 (u3fixd3's row3/drill, today's paths; `FORCE=1` drills fact-FAILS rows); row sets `g4.tsv`, `g5.tsv` (u3fixd3's), `gW.tsv` (named witnesses), `gF.tsv` (hazard rows). Queue job `200-u3bdplan-drillB` (also runs `cells.sh`).
  - `rowD4.sh`, `patchD.py`, `gD.tsv` — F-8, 3d-D's forced elision (u3fixd3's, composed leg via `patch4.py`); queue job `200-u3bdplan-drillD`.
  - `cells.sh` — the bench's Part A lookaround cells, today vs plant.
  - `fz.py`, `drvM.c` — u3fixd3's token fuzz vs the oracle (`U3_ORACLE_DIR`).
  - `summarize.py SCRATCH` — every figure 12.3 quotes or owes, from the three jobs' raw outputs.
  - `200-u3bdplan-census`, `200-u3bdplan-drillB`, `200-u3bdplan-drillD` — the queue job scripts (`--ready` keeps out of 20:00-01:00).
- `out/` — the three queue jobs' small outputs (lane u3bdfill): `summary.txt` (`summarize.py`), `cells.tsv`, `drillB/`, `drillD/` raw rows, `census_movers.tsv` (the 146 fact-HOLDS/FAILS movers), `census_err_classes.txt` (the 578 compile diagnostics by class), `census_anomalies.py`, `census_errclasses.py`. `census.tsv` (1.2 MB) stays in scratch.
