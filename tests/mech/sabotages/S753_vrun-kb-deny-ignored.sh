#!/usr/bin/env bash
# S753 ([MEMFN] R-13 follow-up, lane rankuse, 2026-10-09) -- the KB deny ignored: the cli case for --memfn=no-vrun-kb and G2's deny-kb class.
# Re-aimed at R-64 U1 step 2 (walk_vector.md §3.2 H2, §9.1; lane r64u1): fn_in's site and predicate moved into its named first member `lv` (mf_lvin, READY-U1-5): `x->site` reads `x->lv.site`.
SAB_ID='S753-vrun-kb-deny-ignored'
SAB_FILE='memfn/src/vrun.c'
SAB_SUITES='cli g2simd'
SAB_DESC='--memfn=no-vrun-kb does nothing: the second filter position is always read'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S753. docs/dev/lanes/rankuse_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (kit_opt_denied(x->lv.site->opts, "vrun-kb")) return -1;'
SAB_AFTER='    if (0 && kit_opt_denied(x->lv.site->opts, "vrun-kb")) return -1;   /* SABOTAGE S753 */'
