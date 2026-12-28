#!/usr/bin/env bash
# S5752 -- R-62 B-walk-table: B-walk-table's bound is `<=`: the walk reads the byte at the subject's end.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the driver's guard page at s + n (READS) faults or the read-limit check fails.
SAB_ID="S5752-walk-table-bound-le"
SAB_FILE="memfn/src/window_find.c"
SAB_SUITES="g2win"
SAB_DESC='B-walk-table'"'"'s bound is `<=`: the walk reads the byte at the subject'"'"'s end'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5752."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kb_printf(b, "{ size_t %s = %s; while (%s < %s && !%s[%s[%s]]) %s++; %s = %s; } ", rc->K, rc->C,'
SAB_AFTER='    kb_printf(b, "{ size_t %s = %s; while (%s <= %s && !%s[%s[%s]]) %s++; %s = %s; } ", rc->K, rc->C,   /* SABOTAGE S5752 */'
