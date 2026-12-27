#!/usr/bin/env bash
# S5758 -- R-62 B-walk-table: E-find's define does not write its search row's file-scope text: B-walk-table's walk reads a table that is not there.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the generator holds every table-and-cursor site's file-scope text to
# a 256-byte stop table equal to the stop's set ("walk table"), so it fails before the family is compiled
# (46 FAILs on the Mac, a first run; 44 in the cloud). But the plant ALSO leaves the table undeclared, so
# the family's g2w_sites.c cannot compile ('g2w..._st' undeclared) whatever the generator says: by C's own
# rule, on every compiler. Declared DETECTED, mech read that compile failure as ANOMALY (cloud mechrows run
# 52125273168, lane r62fix); the missing declaration is [MECH-NOCOMPILE]'s own case, so COMPILE-CATCH.
SAB_ID="S5758-walk-table-define-unwritten"
SAB_FILE="memfn/src/window_find.c"
SAB_SUITES="g2win"
SAB_DESC='E-find'"'"'s define does not write its search row'"'"'s file-scope text: B-walk-table'"'"'s walk reads a table that is not there'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5758."
SAB_EXPECT=COMPILE-CATCH   # [MECH-NOCOMPILE] designed: the define left unwritten leaves B-walk-table's table undeclared (lane r62fix)
SAB_COUNT=1
SAB_BEFORE='    if (w->srch->define && w->srch->define(art, &rc, out)) return -1;'
SAB_AFTER='    /* SABOTAGE S5758 */'
