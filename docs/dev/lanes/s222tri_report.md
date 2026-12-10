# s222tri report: cloud mech ANOMALY on S222

## Summary
Cloud run 48415078121 (mech shard 70/90, main e03a53951) read S222-start-stamp-forked-from-selection as ANOMALY. Cause: the row's AFTER text calls `dfa_needs_seed(fd)`, which no longer exists in src/. The seed facts became `pcrec_dfa_*` accessors (u3s1 SEED-FACT-ACCESSORS, 64b516d26, and 3e8a38baf; the last static call site went with 4a3d0c632 k182fix). The planted tree did not compile. Fix: AFTER calls `pcrec_dfa_needs_seed(fd)` (same arity, same meaning); intent unchanged. No src/ edit.

## Diagnosis
- BEFORE still matches (`dfa_search_start_name`, src/gen/emit_dfa.c:10809), so the anchor checker (`scripts/m6read_check_sab_anchors.py`: 1695 rows, "all anchors resolve") stayed green.
- CLASS: the anchor checker proves only that BEFORE occurs in SAB_FILE. Nothing at landing compiles AFTER; only a mech build does, and mech runs in the cloud/full suite, not per landing. So a rename of a symbol that only an AFTER uses breaks the row silently until the next mech run. A landing that renames a helper greps src/ and tests, and the plant text is a shell string in tests/mech/sabotages, so a grep for the helper finds it only if the lander looks there (S220 comments still name `dfa_needs_seed`, harmless).
- Sibling exposure: scratch heuristic (callee names present in AFTER but not BEFORE, absent from code lines of src/ lib/ cli/ memfn/src shared/): over 1695 rows it flagged S222 plus 9 others, each a false positive (symbols the plant itself defines, locals, a hex literal, an intrinsic: S519, S552, S57, S68, S789, S86, S897, S907 and one more). After the fix: 0 other rows with a vanished callee. Callee-only: renamed types, fields and macros are not covered.
- Suggested follow-up (not built; a check belongs to the owner's call): a per-landing compile-the-AFTER lint, or this callee heuristic added to the anchor checker.

## Fix
tests/mech/sabotages/S222_start_stamp_forked_from_selection.sh: one token, plus a RE-AIMED note. `python3 -I scripts/m6read_check_sab_anchors.py`: all anchors resolve, all runner plants apply.

## STATE AT HANDOFF
Cloud validation OWED: `scripts/cloudrun --owner main --kind mechrows --rows S222 --ref <tip>`; expect DETECTED (red on plant), green off. Rulings file: none read/empty.
