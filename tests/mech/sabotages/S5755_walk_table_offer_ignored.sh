#!/usr/bin/env bash
# S5755 -- R-62 B-walk-table: B-walk-table's predicate does not read the offered table: a stop pcrec offers a table for takes the kit's own.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the generator's walk-table check fails at every offered stop of six or more (the `offered` floor falls).
SAB_ID="S5755-walk-table-offer-ignored"
SAB_FILE="memfn/src/window_ren.c"
SAB_SUITES="g2win"
SAB_DESC='B-walk-table'"'"'s predicate does not read the offered table: a stop pcrec offers a table for takes the kit'"'"'s own'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5755."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !w->table[w->stop_ix] && kit_set_cmps(w->set[w->stop_ix]) >= WF_WALK_TABLE_CMPS &&'
SAB_AFTER='    return kit_set_cmps(w->set[w->stop_ix]) >= WF_WALK_TABLE_CMPS &&   /* SABOTAGE S5755 */'
