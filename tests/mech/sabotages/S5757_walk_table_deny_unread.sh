#!/usr/bin/env bash
# S5757 -- R-62 B-walk-table: B-walk-table's predicate does not read `byte-table`: --memfn=no-byte-table no longer restores B-walk's text.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the generator's walk-table check fails at every denying site of six or more (the `denied` floor falls).
SAB_ID="S5757-walk-table-deny-unread"
SAB_FILE="memfn/src/window_ren.c"
SAB_SUITES="g2win"
SAB_DESC='B-walk-table'"'"'s predicate does not read `byte-table`: --memfn=no-byte-table no longer restores B-walk'"'"'s text'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5757."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           !kit_opt_denied(((const ren_x *)x)->s->opts, "byte-table");'   # re-anchored by lane r62fix (r397 STRUCT-4's x->s tidy)
SAB_AFTER='           1;   /* SABOTAGE S5757 */'
