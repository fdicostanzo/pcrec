#!/usr/bin/env bash
# S5765 (K264, lane k264fix, 2026-12-27; review r398 F3, plant M1) -- repeated held header lines counted once: a compound whose parts hold the same #include quotes a figure short by the other copies.
# limits.md 8.3 paragraph 1: every quoted length is the SIMD-off length exactly.
# Detector (arm simdfloor): simd_floor_check.py's FIG_EXTRA cell `^a|b$ --emit-main`, which holds repeated lines (the `--trace` cell holds one and stays green).
SAB_ID='S5765-repeated-held-lines-counted-once'
SAB_FILE='src/gen/memfn_stamps.c'
SAB_SUITES='simdfloor'
SAB_DESC='a header line held more than once is counted once'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5765. docs/dev/lanes/k264_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_count_moved(c, nlines);'
SAB_AFTER='    pcrec_sb_count_moved(c, nheld ? nlines / nheld : 0);   /* SABOTAGE S5765 */'
