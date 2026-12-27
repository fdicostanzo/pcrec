#!/usr/bin/env bash
# S5733 -- K229: E-func is narrower than its contract.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5733-func-row-narrower"
SAB_FILE="memfn/src/window_frame.c"
SAB_SUITES="memfnfinder"
SAB_DESC='E-func asks for a stated subject floor, so a site that states no floor leaves the row for another'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5733."
SAB_REACH_POP='tests/memfn/run_finder.sh|^PURITY_TRACED_EFUNC=|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='s->wfloor != MF_WFLOOR_EXPR && e_legacy_holds(x)'
SAB_AFTER='s->wfloor == MF_WFLOOR_SUBJECT /* SABOTAGE S5733 */ && e_legacy_holds(x)'
