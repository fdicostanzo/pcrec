#!/usr/bin/env bash
# S5762 (K264, lane k264, 2026-12-27) -- a selector's replaced call line stands for no SIMD-off text (K264 as found): every mover quotes a figure one call line short.
# limits.md 8.3 paragraph 1: every quoted length is the SIMD-off length exactly.
# Detector (arm simdfloor): simd_floor_check.py's size-figure legs.
SAB_ID='S5762-replaced-call-counts-nothing'
SAB_FILE='src/gen/memfn_sites.c'
SAB_SUITES='simdfloor'
SAB_DESC='a selector'\''s replaced call line stands for no SIMD-off text (K264 as found)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5762. docs/dev/lanes/k264_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_simd_close_as(ps->sb, bracket_stands_for(ps));'
SAB_AFTER='    (void)bracket_stands_for(ps);
    pcrec_sb_simd_close(ps->sb);   /* SABOTAGE S5762 */'
