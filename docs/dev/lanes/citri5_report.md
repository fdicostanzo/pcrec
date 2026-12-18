# citri5 report: main CI red at cb25dbfb5 (run 49847108607)

## Verdict
Real, test-side stale pin; not infrastructure, not flaky. Fixed on lane/citri5 (two sabotage rows, text only). No src/ change.

## Cause
Job "test / shard (5/18)" failed in "Run the shard": `make[1]: *** [Makefile:761: test-codegen] Error 1` (run_group 22/23). The failing check is `FAIL: [SABANCHOR]` (scripts/m6read_check_sab_anchors.py): 2 stale anchors among 1753 rows, `S1047_composition_producing_floor_raised.sh` and `S1048_composition_artifacts_floor_raised.sh` (`scripts/emit_sweep.py ANCHOR NOT FOUND`). The esfloor landing (00814208f, cause 9d3f6fb0b's deliver_zerocall fixture) re-pinned the `--engine=vm` arm in COMPOSITION_EXTRA_PINS 39/90 -> 40/94 but left these two rows' SAB_BEFORE/SAB_AFTER (and the figure in their comments) at the old text. Gather failed only as a consequence; the other 17 shards and make strict were green. Reproduced locally in seconds: the checker reads the same 2 stale rows on main.

## Class
Defect class: a sabotage row's anchor text is a copy of a pinned figure; a re-pin of the figure that does not re-derive the rows naming it leaves the row certifying nothing.
House rule broken: the re-pin discipline "RE-PIN EVERY MANIFEST/COUNT/PIN YOUR CHANGE MOVES, readers found by grep" (BOILERPLATE Delivery bar) and tests/mech/sabotages/CLAUDE.md Conventions (re-derive anchor from the live source). esfloor ran the emitsweep arm but not the anchor checker (the seconds-long script the Delivery bar names for any change touching the tree's pinned text).
Sibling-site count: 2 rows were stale; the other emit_sweep.py rows read clean. `grep -lE "SAB_FILE='scripts/emit_sweep.py'" tests/mech/sabotages/*.sh` = 7 rows; `grep -lE "SAB_BEFORE=.*(floor|FLOOR)" tests/mech/sabotages/*.sh` = 13 rows that copy a floor figure. Other S1047/S1048 mentions (measured_mech.tsv, cloud_mech_shards.tsv, kit_notes tsvs) carry ids only, no figure.
Class-level fix shape: any change to a PINS / COMPOSITION_EXTRA_PINS figure runs `python3 -I scripts/m6read_check_sab_anchors.py` in the same change (it exists and names the stale row, which is the mechanism relied on; it caught this at rc!=0 locally in seconds). A structural alternative (rows deriving BEFORE from the live pin) is a larger change and not proposed here.

## Fix
tests/mech/sabotages/S1047_*.sh and S1048_*.sh: SAB_BEFORE re-read to the live text (40 / 94), SAB_AFTER to +1 (41 / 95), comment and SAB_DESC figures updated (re-pinned from 39 / 90 by [ESFLOOR]). Test-side only.

## Validation
- `python3 -I scripts/m6read_check_sab_anchors.py` in the worktree: rc=0, "sabotages checked: 1753 (1833 anchor sites)", no STALE ANCHORS (before: 2).
- NOT run (OWED to the manager at landing, cheap): `bash tests/mech/run_sabotage_matrix.sh S1047 S1048` to confirm both plants still read DETECTED against emitsweep; the +1 plants are by construction the same shape as before.
- Newer push a69634a69 (README only): CI run 50343870054 was in_progress (50 s old) when checked; not waited on. It contains the same stale rows, so expect the same shard 5 red until this branch lands.
- Premise holds: shard 5 and gather were the only failed jobs in 49847108607.

## STATE AT HANDOFF
OWED: none (optional matrix confirm named in Validation).
Branch lane/citri5, fix and report committed. Rulings applied: none (file empty). Owed runs: none queued; optional matrix confirm named above. Not added to the lanes history index (no index entry found for sibling esfloor either; manager to place if wanted).
