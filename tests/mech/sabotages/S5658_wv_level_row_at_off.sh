#!/usr/bin/env bash
# S5658 -- R-64 U3: A level row admitted at OFF (two sites: wv_define's no-level return and wvt_holds's level test). Net: C18 (c) `SIMD FUNC ... replaced no floor call` (the walk selector is then in OFF too, not WHOLLY inserted, so the walk exemption does not apply: rev 4.1 r414 W7) and simd_guarded_check.py PLAIN (stamp 0 at the default). RE-PLANTED (lane r64u3, 2026-12-30): the first plant admitted EVERY level at OFF, so the OFF artifact carried every family's level text at once, compiled nowhere, and the matrix read ANOMALY (a missing intrinsics header on the Mac, 7655 checks red); the plant now admits the HOST family's walk base level only (q16 or w16, chosen by the kit's own compile), so the OFF artifact compiles natively and the net is C18's text legs.
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5658-wv-level-row-at-off'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk'"'"'s level rows are admitted at -fno-memfn-simd, so the OFF artifact carries the walk selector and a level body'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5658. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - --pattern "\\d{8}" | grep -q "_wv("; then echo OFF-HAS-WV; else echo OFF-NO-WV; fi'
SAB_REACH_EXPECT='OFF-NO-WV'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!art->levels || !out->simd_open || !out->simd_close) return 0;'
SAB_AFTER='    if (!out->simd_open || !out->simd_close) return 0;   /* SABOTAGE S5658 */'
SAB_FILE2='memfn/src/window_find.c'
SAB_BEFORE2='    if (!in->lv.brackets || !(in->rc->art->levels >> d->level & 1)) return 0;'
SAB_AFTER2='#if defined(__aarch64__)   /* SABOTAGE S5658: the host family base level only, so the OFF artifact compiles natively */
#define S5658_HOST (1u << mf_formlv[FLV_WV_Q16].level)
#else
#define S5658_HOST (1u << mf_formlv[FLV_WV_W16].level)
#endif
    if (!in->lv.brackets || !((in->rc->art->levels ? in->rc->art->levels : S5658_HOST) >> d->level & 1)) return 0;   /* SABOTAGE S5658 */'
