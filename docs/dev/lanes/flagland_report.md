# flagland report

STATE: delivered

## Summary
Merged main (7467698ea) into lane/flagland (merge commit 5e0043721). The [FLAG-DEMOTE] branch now carries main's U3 `group_offsets` fact. No design choice was needed.

## Conflicts
Premise held: exactly three files conflicted.
- src/facts/facts.def: kept the branch's column form (trailing XKEY column, internal keys for demoted denies) and added main's new `GROUP_OFFSETS` row (deny 0, `src/facts/groups.c`, xkey 0) plus main's `KINDS` dependency `"group_offsets"`. The new row names no demoted flag.
- docs/dev/history/claude_md/docs__dev__lanes.md: kept both sides' entries.
- tests/ci/cloud_mech_shards.tsv: generated; regenerated with `make cloud-reweight KIND=mech` (the plan script alone only prints). The axes table was also stale, so `make cloud-reweight KIND=axes` was run. `tests/ci/cloud_population.sh` passes for all kinds.
- Semantic seam scan: main's diff since 39349f6ef adds no spelling of the removed `-fno-` flags or `PCREC_NO_` macros (only NO_PRODUCER matches). Remaining mentions of removed macros are comments on the branch side.

## Validation
- `make -j8` under boxlock: rc 0.
- `make strict`: rc 0.
- `make test-codegen`: rc 0 (23/23 scripts in the last group; no make Error lines).
- `python3 -I scripts/m6read_check_sab_anchors.py`: rc 0, no stale rows.
- Identity spot check: 186 patterns (the corpus subset yielded 186, not 200) from tests/base, captures, classes and atomic_groups, compiled with `--emit-main` by main's build/pcrec and by this build: 0 byte differences, 0 exit-code differences.
- Logs: /var/tmp/pcrec-pcrec/scratch/flagland/.

## Cloud runs
At 5e0043721, pushed and proven by ls-remote: cloud/main/test/flagland, cloud/main/mech/flagland, cloud/main/axes/flagland. Verdicts OWED (arrive as CLOUD-DONE via queuewatch).

## STATE AT HANDOFF
Rulings applied: none (rulings file empty). Merge committed; the three cloud runs are OWED. Nothing queued on the box.
OWED: none on the box queue (the three cloud verdicts above arrive via queuewatch)
