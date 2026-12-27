#!/usr/bin/env bash
# S5750 -- R-62 B-walk-table: B-walk-table's stop table holds 1 for every byte OUTSIDE the stop's set.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the generator holds the table's bytes to the stop's set ("walk table" fails) and the driver's answers go wrong.
SAB_ID="S5750-walk-table-inverted"
SAB_FILE="memfn/src/window_find.c"
SAB_SUITES="g2win"
SAB_DESC='B-walk-table'"'"'s stop table holds 1 for every byte OUTSIDE the stop'"'"'s set'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5750."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        kb_printf(&b, "%s%d", x ? ", " : " ", kit_pos_in(w->set[w->stop_ix], x) ? 1 : 0);'
SAB_AFTER='        kb_printf(&b, "%s%d", x ? ", " : " ", kit_pos_in(w->set[w->stop_ix], x) ? 0 : 1);   /* SABOTAGE S5750 */'
