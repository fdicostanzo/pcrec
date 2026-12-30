# Lane waycmp: a test that finds a pattern refused although another form fits (2026-12-30, sonnet)

## Built

- `tests/codegen/run_fallback_table.sh` section (h), with `fallback_forms.py` and `fallback_forms.tsv` beside it.
  Each pattern is compiled by default and under `-fno-prefilter`, `--engine=vm`, `--unroll=1`; then the default again with
  the total and the code limit 400 bytes above the smallest of the three. A refused default that another form fits is a
  FAIL, also when it is refused with the limits out of the way. One exception, as ruled: the smallest form is `--unroll=1`
  and the run took `unroll-rescue`. No table, nothing in `src/`.
- Patterns: K177, K179, K207 (five and seven deep) and K278 by name, and 130 corpus patterns with a counted repeat
  (seed 1, drawn once, committed). Corpus only, not pcrec-bench.
- Floors: 115 limits asked (120 today) and 3 refused defaults asked (3 today). Each named pattern must be asked something.
- One lowered compiler, built with the section's trace compilers; a pool of at most 8 (`FORMS_J`), the five named
  patterns also run alone and compared. Sabotage row S5964; mech shard table regenerated.

## Checked

- On this branch (lane/k278's `src/`): nothing found. 135 patterns, 120 limits asked, 3 refused defaults, 2 excepted
  (both c013, `(ck*?|k*+b){2}+\1+`, the two limits). The whole section script: 318 pass, 0 fail.
- On main 957f976d2: finds K278 (total limit 55619 refused, `--engine=vm` fits). The same run also flags the seven-deep
  K207 pattern and one corpus pattern (c034); both pass on lane/k278, so K278's fix is what answers them.
- On the compiler of the day before each fix (4 patterns each shown by name): K177 (b5d43956f), K179 (74208f878), K207
  five and seven deep (e76235b16) each go red.
- S5960's plant (by hand, borrowed copy): section (h) reds with main's five lines. So S5960 is reused for "K278 comes
  back"; no second row.
- S5964 (a refused default skipped): DETECTED at d867bed86, `fallbacktable:1fail/317pass` (the refused-default floor).
- Serial (`FORMS_J=1`) and `FORMS_J=4` print the same lines. The section's compiles take 18 s on 4 processes.
- `cloud_population.sh` green after the reweight; `check_sab_reach_arms.py --selftest` and `m6read_check_sab_anchors.py`
  green.

## Limits

- It sees the three forms and the patterns it is given. A way back that only another switch offers is not seen.
- The sample has counted repeats only, as the review's; with lookarounds it meets cells that are refused by design.
- The byte limits are the only ones lowered; node, state and product limits are met only by the named patterns.

## STATE AT HANDOFF

- Cloud runs sent as the last act, not waited for: `test` and `mechrows` (S5964, S5960) on lane/waycmp.
- Not run here: the whole `make test` (the cloud `test` run covers it). Last ruling applied: R-1.
OWED: none
