#!/usr/bin/env bash
# S5761 (K264, lane k264, 2026-12-27) -- the MEMFN_FORMS stamp counts as written, not as the SIMD-off value it stands for: every mover quotes a figure as long as its form names are longer than `none`.
# limits.md 8.3 paragraph 1: every quoted length is the SIMD-off length exactly.
# Detector (arm simdfloor): simd_floor_check.py's size-figure legs.
SAB_ID='S5761-forms-stamp-counted-as-written'
SAB_FILE='src/gen/memfn_stamps.c'
SAB_SUITES='simdfloor'
SAB_DESC='the MEMFN_FORMS stamp counts as written, not as the SIMD-off value it stands for'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5761. docs/dev/lanes/k264_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='pcrec_sb_stamp_str_simd(s->sb, s->upper, name, value, "none");'
SAB_AFTER='pcrec_sb_stamp_str_simd(s->sb, s->upper, name, value, value);   /* SABOTAGE S5761 */'
