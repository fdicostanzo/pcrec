#!/usr/bin/env bash
# S5753 -- R-62 B-walk-table: B-walk-table's floor one compare too high (7): a stop of six written compares keeps B-walk.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the generator's walk-table check (G2's own count, floor 6) fails at every six-compare site, and the c6 cell floor falls.
SAB_ID="S5753-walk-table-floor-up"
SAB_FILE="memfn/src/window_ren.c"
SAB_SUITES="g2win"
SAB_DESC='B-walk-table'"'"'s floor one compare too high (7): a stop of six written compares keeps B-walk'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5753."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !w->table[w->stop_ix] && kit_set_cmps(w->set[w->stop_ix]) >= WF_WALK_TABLE_CMPS &&'
SAB_AFTER='    return !w->table[w->stop_ix] && kit_set_cmps(w->set[w->stop_ix]) >= WF_WALK_TABLE_CMPS + 1 &&   /* SABOTAGE S5753 */'
