# rxtfix3 report

## Premise test
Not run as a full unmodified `make test-codegen` (box queue was busy; owed to the queued job). The two items were reproduced by their own checks on the unmodified branch: the K37 grep (`grep -lE '^[^#]*\bpcrec_run\b'` then the gen_timeout.sh source test) named only S3985_part_compile_drops_defs.sh; `python3 scripts/m6read_check_sab_anchors.py` printed `STALE ANCHORS: 1` = S3654 src/core/compound.c SITE 2 ANCHOR NOT FOUND. No other item.

## Fixes
1. S3985: the only `pcrec_run` text was inside SAB_REACH_POP, a grep pattern for a target script's line, not a call. The row never calls it, so sourcing gen_timeout.sh would be a no-op that satisfies the check by pretence. Respelled the pattern `^pcrec_ru[n] ...` (same ERE meaning; the same bracket spelling K37's own regexes use). Defect class: a check's textual scan matching DATA that names its subject.
2. S3654 SITE 2: rxtcomp2 added `w->cx->defs, w->cx->compose,` (K175) to the part_compile call in src/core/compound.c. Both SAB_BEFORE2 and SAB_AFTER2 gain the same 5 lines (comment and args) so the plant is unchanged: outer arena as hold, and `if (0 && uses)`. No backticks in the added comment (a double-quoted field would run them).

## Sibling count
Rows whose non-comment text names `pcrec_run`: 1 of 1600 in tests/mech/sabotages (S3985); lacking the source line: 1. No other sibling. Anchor script over all 1600 rows (1672 sites): STALE ANCHORS 1 (S3654); after the fix none; runner plants 81 all apply.

## Gates
- anchors script: clean after fix (no STALE line).
- Drill of S3985 (matrix, run directly): DETECTED, pops 1/1 and 1/1, compound 2fail.
- Drill of S3654 (red on plant, green unplanted): the direct run YIELDED to queued box jobs and hit my 590 s timeout; OWED as queue job 281-rxtfix3-mech (log via scripts/monread). Its first attempt also surfaced the backtick FATAL, fixed.
- OWED: 280-rxtfix3-codegen (make -k test-codegen test-registry).

## STATE AT HANDOFF
Commits on lane/rxtfix3 (tests only). Rulings file empty at every check; no R-n applied. Owed keys: 280-rxtfix3-codegen, 281-rxtfix3-mech (expect `== mech run COMPLETE: 2 rows`, S3654 DETECTED).
