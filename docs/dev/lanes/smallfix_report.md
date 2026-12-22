# smallfix: K205 and the sweep tool's reach floors

## Summary

K205 is fixed. `scripts/emit_sweep.py` now has one reach-floor table keyed by a run's extra options and borrows no row. Two corpus sweeps are OWED (identity gate, fresh floor measurement): they wait on the box lock behind hours of queued jobs.

## What was fixed

- Cause confirmed: `co_char_min` and `co_char_has` (src/opt/callout.c) scanned a sorted interval list from its start per lookup. `pcrec_cpset_first` (src/core/cpset.c) is now the one search over any interval list and both use it.
- Instructions of the refusal, n = 2,000 / 4,000 / 8,000: 46.3 / 180.2 / 711.9 M before, 2.7 / 5.1 / 9.8 M after; refusal messages compared at n = 20, identical.
- Sibling fixed: `cls_polarity` (src/opt/possessify.c). Siblings listed, not changed: in the K205 entry.
- Witness: tests/resource section 1f, `comin` and `cohas`, on the refusal, ceiling 16 compared intervals per lookup.
- Floors (`REACH_FLOORS`): default 4920/4920/4920; `--engine=vm` 4920/4920/4920 (the default row's c-vm figure, 4,973, not re-measured); `--engine=dfa` c-default 4770 (measured 4,818 and 4,826), c-vm, emit-ir and composition dropped. Any other options: a loud `REACH FLOOR: NONE DECLARED` line, red only on an empty stream.
- Consequence to rule on: the identity gate's `--extra` arms (`-e utf8`, `-fno-X`, `--memfn=no-X`, `--no-captures`, `--trace`) borrowed the default floors until now and have no row, so a partial fall of reach on both sides of such an arm is no longer red.
- Sabotage rows S5030, S5031 (resource), S5032 (emitsweep); S4882 re-anchored to the renamed search. Cloud mech shard table regenerated.

## Checks run

Direct exit codes, this worktree:

- `make strict` 0; `make test-core test-cpset-structure test-callouts` 0.
- tests/resource/run_resource_tests.sh: 77 passed, 0 failed (before the sabotage plants).
- scripts/tests/emit_sweep.py.test: 0, 40 passed. A stream one under its row's floor is asserted red there.
- tests/codegen/run_cpset_structure.sh 0 (29 passed), allow lists unchanged.
- S5030 red (`comin` 500,546 steps for 1,006 lookups), S5031 red (`cohas` 1,003 for 4), S5032 red (`AssertionError: ['-i']`).
- cloud_population.sh, check_sab_reach_arms.py --selftest, m6read_check_sab_anchors.py: 0.
- summary_lint --drift: 2 summaries drifted on anchors this lane did not move.

## STATE AT HANDOFF

Rulings file: header only, no entry. OWED:

1. Identity gate (not run): `scripts/emit_sweep.py --ref <main> --tree-rev <tip> --streams c-default,c-vm,emit-ir,composition,facts`, and the same with `--extra-base='-e utf8'`. 1 moved byte stops the landing.
2. A clean full `--extra=--engine=dfa` sweep ending rc 0 and a fresh `--engine=vm` reach figure (not run): `--ref-bin B --bin B --no-self-check --no-differ-floor --extra=--engine=X`.
3. `REACH_ONLY=1` on S5030-S5032, S4881, S4882 (timed out waiting on the box lock).
4. Cloud runs `cloud/main/test/smallfix` and `cloud/main/mechrows/smallfix.rows.*`: dispatched at handoff, verdicts to main.
