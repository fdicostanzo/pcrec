# u3fixd evidence (lane u3fixd, 2026-12-09; design only, no compiler change)

Every run used the worktree's own build at 7393fb645 (`build/pcrec`, `build/pcrec-harness`,
`make -j16` under `scripts/boxlock run`, nice 19, `scripts/watchdog`). Scratch:
`$PCREC_TMPDIR/scratch/u3fixd/`.

- `scripts/census.sh` + `plt_list.tsv` -> `plt_census.tsv`: fix C's sibling census. Each pattern
  compiled, built `gcc -O2 -std=gnu11 -fPIC -shared` (the bench adapter's phase-2 shape), and every
  call/jmp through the PLT to a symbol the same object DEFINES listed (objdump + nm). Rows 1-16 are
  default flags, rows after the first block add `--features all`.
- `scripts/fresh_fact.py` + `fact_list.tsv` -> `fresh_fact.tsv`: fix B's S0-IS-FRESH fact computed
  from each emitted lever artifact's own tables (forward table, byte classes, priming table, start-
  index column), for the bench's nine primed cells and the hazard witnesses.
- `scripts/hazard.sh` (with `patch_reentry.py`, `fuzz.py`, `drv1.c`, `drvf.c`) -> `hazard.txt`: fix
  B's soundness experiment: the in-scan PRIMED handoff re-entry hand-patched into the emitted C with
  NO fact guard, on two witnesses where the fact FAILS (K = 0 and K = -4) and one control where it
  HOLDS (K = -4); per artifact a named witness, a random-alphabet fuzz and a token fuzz (30,000
  subjects each, python3 `re` as the base-tier oracle), with the count of re-entry moves the patched
  path made (its REACH).
