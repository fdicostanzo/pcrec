# u4tri3 report: S1340 ANOMALY after unit 4

## Summary
Cloud mech run 50656322381 (unit4fix 6b9d0aaef) shard 43: row S1340-own-frame-inlined = BUILD-FAILED ANOMALY. Stale plant, NOT a unit 4 regression. Re-anchored (plant now `inline`, drops noinline) and DETECTED (compstack:25fail/53pass) on lane/u4tri3.

## Diagnosis
- ANOMALY = the plant (or its build) did not produce a measurable arm (anchor drift, apply/build failure); tests/mech/CLAUDE.md "undeclared compile failure stays ANOMALY"; ceiling pinned 0.
- Reproduced locally on 7a1423011 (single-row runner): BUILD-FAILED ANOMALY. Manual git-archive copy with the plant: every error is in src/facts/landctx.c (new in unit 4; absent on main): `inlining failed in call to always_inline lb_walk/lc_pwalk_cat/lc_pwalk: recursive inlining / inline-insns limit`. landctx.c marks 5 recursive walkers PCREC_OWN_FRAME; gcc cannot honour always_inline on recursive functions. Anchor (SAB_BEFORE at internal.h:521) was intact.
- Main 96f8bdae3: landctx.c does not exist there, every other marked site (req.c 15, emit_vm.c 25, nfa.c 13, possessify.c 6, groups.c 1, startset.c 1) builds under always_inline, so it was green (reasoned from the tree, not re-run).
- CLASS: a plant that forces a property (always_inline) on EVERY site of a shared macro breaks when a new site cannot take it. Siblings: grep -l PCREC_OWN_FRAME tests/mech/sabotages = 4 rows (S101, S446, S3470, S1340); only S1340 plants the macro itself; S3470 plants file-scoped nfa.c (unaffected). always_inline plants elsewhere (S1112-S1121, S1896, S3515-S3517) target other macros/files.

## Fix
tests/mech/sabotages/S1340_own_frame_inlined.sh: SAB_AFTER `#define PCREC_OWN_FRAME inline   /* SABOTAGE S1340 */` (no noinline; compiler decides), desc and header comment updated. No allowlist row added. Prior-14-day row count irrelevant (re-anchor, not exception).

## Checks
- Plant builds (rc=0, 0 errors) and run_compile_stack.sh: 25 failed / 53 passed -> DETECTED.
- `bash tests/mech/run_sabotage_matrix.sh S1340` on lane tree: DETECTED, anomalies 0.
- Cloud mechrows run: see STATE AT HANDOFF.

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Branch lane/u4tri3 committed. Cloud S1340 run result: filled below by the OWED line if any.

OWED: cloud mechrows S1340 @ 8cf68bc28. DONE line: `cloudrun: DONE rc=0 pushed 8cf68bc28 -> cloud/main/mechrows/u4tri3-s1340.rows.S1340 owner=main kind=mechrows; verdict arrives as CLOUD-DONE via queuewatch (not waiting)`. ls-remote: `8cf68bc28a7530e374c8cbc80e2bf02e4810c8d3	refs/heads/cloud/main/mechrows/u4tri3-s1340.rows.S1340`. Verdict via CLOUD-DONE. (Note: the report commit precedes this OWED text; amend commit follows.)
