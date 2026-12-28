#!/usr/bin/env bash
# S5751 -- R-62 B-walk-table: B-walk-table's own cursor is not handed back: the walk finds the stop and the candidate stays where it was.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the test drops the stop the find proved, so candidates the walk passed are taken as matches (DECIDE/COMPL answers).
SAB_ID="S5751-walk-table-cursor-kept"
SAB_FILE="memfn/src/window_find.c"
SAB_SUITES="g2win"
SAB_DESC='B-walk-table'"'"'s own cursor is not handed back: the walk finds the stop and the candidate stays where it was'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5751."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kb_printf(b, "{ size_t %s = %s; while (%s < %s && !%s[%s[%s]]) %s++; %s = %s; } ", rc->K, rc->C,'
SAB_AFTER='    kb_printf(b, "{ size_t %s = %s; while (%s < %s && !%s[%s[%s]]) %s++; (void)%s; (void)%s; } ", rc->K, rc->C,   /* SABOTAGE S5751 */'
