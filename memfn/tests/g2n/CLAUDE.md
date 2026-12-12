# memfn/tests/g2n/ — G2-N, the D27-blinded NEON V test

Answer-and-read-bound test of artifacts compiled at `-fmemfn-simd=armv8-a` (neon_v.md §8.2); `make test-memfn-g2n`, arm64 hosts only, mech suite `g2n` (S4500-S4503).

Editing here: read NOTES.md first (the content is the blinded author's: do not edit its space, oracles, floors or expectations).

- `NOTES.md` — the standing rule, the pointers and history.
- `run_g2n.sh` — the one command: pool of per-pattern jobs, aggregation, floors, trailer.
- `g2n_job.py` — one pattern: generate, compile twice, drive, compare.
- `gen_g2n.py` — the generated pattern space and subjects.
- `g2n_driver.c` — the guard-page driver.
- `g2n_sabotage.sh` — the runner's own sabotage classes.
- `g2n_sabotage_evidence.txt` — the sabotage runner's recorded output.
