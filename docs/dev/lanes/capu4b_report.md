# capu4b: [ENG-TDFA] U4b, the listing of a composed pattern

## Summary
`pcrec --emit-facts[=ENC] FILE.rxt --target NAME` prints the facts record of that target's compile
(fixcap_design.md section 12). No second renderer and no new column: `compile_sources` gained a `facts` arm that
calls the existing `pcrec_emit_facts` with the target's options, definition set and emission input, the same
ones a compile uses. No emitted artifact moves. Sabotage S5431 (delivered set keyed on the callee's groups) is
DETECTED. S5432 and S5433 are unused. No abi.

Witnesses: `selfcall` and `sitecall` list g4, g5 `tracked(read:delivered)`, g1-g3 `dead`; `zerocall` lists all
five `dead`.

## Decisions
- `--target` is required when the files declare more than one target (the refusal lists the prefixes); files
  that declare no target are refused (a compile says so and exits 0; a listing would have nothing to print).
- An `=ENC` list replaces the target's `encoding`; with none, the file's encoding is used.
- `--callout` and `--code-header` beside a file are refused exactly as for a compile (one shared helper).
- `--emit-facts` is the only query that accepts a file operand; every other keeps its refusal.
- `pcrec_emit_facts` gained a `defs` parameter (`callouts_dump.c` is the precedent for a dump naming
  `pcrec_rxt_compose`); four calls in tests/core/alloc_check.c follow.
- The shipped composition fixtures need `--features all` (they name no features), as their compile does.

## Checks run
- `run_facts_checks.sh`: 25 passed, 0 failed ([facts-cli] 19 refusals plus file listing == `--pattern` listing
  byte for byte; [facts-groups] (d) the three listings).
- `make strict` clean.
- `emit_sweep.py` against the base 63e34429d, whole corpus: c-default, c-vm (8,353 patterns), composition (506
  files), facts (8,353, byte and utf8), dumps: 0 movers, 0 asymmetric. So no sweep is owed.
- S5431 run alone (`run_sabotage_matrix.sh S5431`): facts:1fail/24pass DETECTED.
- `m6read_check_sab_anchors.py`, `check_sab_reach_arms.py --selftest`, `cloud_population.sh` (after
  `make cloud-reweight KIND=mech`), spec_history, plan_lint, doc_lint, doc_census, CLAUDE.md sizes: green.
- `summary_lint.py --drift`: four summaries drifted, none by this lane's files; left alone.

## State at handoff
- OWED: the cloud `test` and `mechrows` (S5431) runs, dispatched at this report's commit; verdicts reach main.
- Rulings file: no entries.
- Merge with lane/capu4a: the only conflict from this lane is `tests/ci/cloud_mech_shards.tsv` (both reweigh;
  take either and rerun `make cloud-reweight KIND=mech`). `git merge-tree` also reports conflicts in
  fixcap_design.md and history/claude_md/docs__dev__lanes.md, files this lane does not touch (capu4a vs main).
  `src/core/internal.h` merges cleanly.
