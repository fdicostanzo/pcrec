# Lane landrm: land unit RM (the search-choice tidy-up) on top of the two waiting landings

Branch lane/landrm, cut from lane/landstack 7c51a1388. Main is not touched.

## Summary

- RM with r281's fixes is merged. No emitted byte moves. Every listed check is green. Nothing is owed by this lane.
- The cloud `test` and `recidentity` runs are dispatched on the final sha; their verdicts are not waited for.

## The merges

| merge | what | conflicts |
|---|---|---|
| 8e4eeaedf | main f6081ae30 (documents, the critic skill) | none |
| 71e5379cc | lane/lookrmfix 999df76b2 (unit RM and r281's fixes) | tests/ci/cloud_mech_shards.tsv only |

- The shard table was regenerated on the merged tree with `cloud_units_plan.py mech` (the kinds table's `reweigh` arguments); cloud_mech_check.sh: 90 shards hold the 1845 sabotage ids exactly once.
- No other pin or count was stale: test-rxtsource, test-startset, test-memfn-d3floor and test-cloud-population are green unchanged.
- Premise: merge 2's diff over src, lib, cli and memfn/src equals `git diff lane/k192fix2 lane/lookrmfix`, apart from two hunks' line offsets.
- Trackers: the ledger line (class major: RM refactors the shared first-row walker), [LOOK-LOCATE]'s status line, look_locate.md's RM text (r281 F2, and F5's sentence under SPAN's briefing list), docs/summary/checkers_lookaround.md, the lanes history index.

## Checks run

On the dev box, at most 4 processes, under the box lock for the suites.

- Identity, lane/landstack 7c51a1388's compiler against this branch's (scripts/emit_sweep.py, self-check passed): 8,140 corpus pattern rows at the default engine, under `--engine=vm`, and under `-e utf8`. 0 movers and 0 asymmetric in all three. (A)/(B) stay as they are.
- rc 0: `make strict`, test-codegen, test-core, test-registry, test-rxtsource, test-startset, test-memfn-d3floor, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population.
- `summary_lint.py --drift`: 0 red. One summary drifted, pred_mapping.md (on [DFA-WIDE-STATES] and docs/dev/pred/from_main.md): this landing touched neither.

## Cloud runs

Dispatched after this report's commit, on the branch's final sha: `test` and `recidentity` under the name landrm, and `mechrows` over the 20 rows lookrm and lookrmfix touched (r281 rules they run again on the fixed commit; the brief named only the first two kinds). Not waited for.

## STATE AT HANDOFF

- Committed; the final sha is in the handback. Rulings file read: empty.
- The manager reads the three cloud verdicts.

OWED: none
- Scratch: /var/tmp/pcrec-pcrec/scratch/landrm/.
