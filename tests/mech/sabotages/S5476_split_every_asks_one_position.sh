#!/usr/bin/env bash
# S5476 (lane caretrm, RM-3; docs/design/caret_scan_design.md) -- the split admission asks for one known start position, so a pattern whose branches hold different start anchors reads as partly anchored.
# Witness: tests/compound/check_declines.py, the named control(s) (?:^|\G)a+ and ^a+|\Gb$.
SAB_ID="S5476-split-every-asks-one-position"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:declines"
SAB_DESC='the split admission asks for one known start position, so a pattern whose branches hold different start anchors reads as partly anchored'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5476."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|check_declines\.py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='!pcrec_start_anchor_all(w->root) &&'
SAB_AFTER='pcrec_start_anchor(w->root) == PCREC_SANCH_NONE &&'
