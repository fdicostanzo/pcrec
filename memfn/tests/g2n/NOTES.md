# CLAUDE.md before the D209 reshape - notes

History, rationale and long per-file detail moved out of CLAUDE.md (D209 shape).

## CLAUDE.md before the D209 reshape (moved verbatim by lane kitguides, 2026-12-12; headings demoted one level; was the title line `# memfn/tests/g2n/ — G2-N, the D27-blinded NEON V test`)

Answer-and-read-bound test of artifacts compiled at `-fmemfn-simd=armv8-a` (neon_v.md §8.2), written from the goal by a D27 author denied `memfn/src/` and `tests/`. Content is the blinded author's: do not edit its space, oracles, floors or expectations. `make test-memfn-g2n`; arm64 hosts only (SKIPS loudly and counted elsewhere); mech suite `g2n` (S4500-S4503).

### Files

- `run_g2n.sh` — the one command: pool of per-pattern jobs, aggregation, floors, `g2n: DONE rc=N ...` trailer; `G2N_SABOTAGE=` self-test classes.
- `g2n_job.py` — one pattern: generate, compile twice with `build/pcrec`, drive, compare.
- `gen_g2n.py` — the generated pattern space and subjects; python `re` and a scalar loop as oracles.
- `g2n_driver.c` — the guard-page driver.
- `g2n_sabotage.sh` — the runner's own sabotage classes (each must turn the run red); `g2n_sabotage_evidence.txt` is its recorded output.

### Pointers

`docs/dev/lanes/g2n_report.md` (the author's report), `docs/dev/lanes/g2nwire_report.md` (the wiring), `docs/design/memfn/neon_v.md` §8.2.
