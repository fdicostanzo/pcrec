#!/usr/bin/env bash
# S5764 (K264, lane k264, 2026-12-27) -- pcrec_sb_splice drops the replaced-piece record: a scratch buffer's stand-ins vanish on the way to the artifact: the MEMFN_FORMS line, rendered in a scratch buffer, counts as written.
# limits.md 8.3 paragraph 1: every quoted length is the SIMD-off length exactly.
# Detector (arm simdfloor): simd_floor_check.py's size-figure legs.
SAB_ID='S5764-splice-drops-replaced-record'
SAB_FILE='src/core/sb.c'
SAB_SUITES='simdfloor'
SAB_DESC='pcrec_sb_splice drops the replaced-piece record: a scratch buffer'\''s stand-ins vanish on the way to the artifact'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5764. docs/dev/lanes/k264_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    dst->simd_instead     += src->simd_instead;'
SAB_AFTER='    /* SABOTAGE S5764 */'
