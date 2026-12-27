#!/usr/bin/env bash
# S5763 (K264, lane k264, 2026-12-27) -- a header line moved ahead of the region is counted nowhere: the 38 compounds with a held <string.h>, and the --trace and --emit-main cells, quote a figure a header line short.
# limits.md 8.3 paragraph 1: every quoted length is the SIMD-off length exactly.
# Detector (arm simdfloor): simd_floor_check.py's size-figure legs.
SAB_ID='S5763-moved-header-line-uncounted'
SAB_FILE='src/gen/memfn_stamps.c'
SAB_SUITES='simdfloor'
SAB_DESC='a header line moved ahead of the region is counted nowhere'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5763. docs/dev/lanes/k264_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    c->simd_instead += (ptrdiff_t)nlines;'
SAB_AFTER='    (void)nlines;   /* SABOTAGE S5763 */'
