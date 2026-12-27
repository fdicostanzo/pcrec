#!/usr/bin/env bash
# S5754 -- R-62 B-walk-table: B-walk-table's floor one compare too low (5): a stop of five written compares takes the table.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the generator's walk-table check fails at every five-compare site (the c5 kept cell falls).
SAB_ID="S5754-walk-table-floor-down"
SAB_FILE="memfn/src/window_ren.c"
SAB_SUITES="g2win"
SAB_DESC='B-walk-table'"'"'s floor one compare too low (5): a stop of five written compares takes the table'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5754."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !w->table[w->stop_ix] && kit_set_cmps(w->set[w->stop_ix]) >= WF_WALK_TABLE_CMPS &&'
SAB_AFTER='    return !w->table[w->stop_ix] && kit_set_cmps(w->set[w->stop_ix]) >= WF_WALK_TABLE_CMPS - 1 &&   /* SABOTAGE S5754 */'
