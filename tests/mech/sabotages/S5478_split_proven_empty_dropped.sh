#!/usr/bin/env bash
# S5478 (lane caretrm, RM-3; docs/design/caret_scan_design.md) -- the split admission does not ask whether the plain compile is proven to match nothing.
# Witness: tests/compound/check_declines.py, the named control(s) ab\A and a\Gb.
SAB_ID="S5478-split-proven-empty-dropped"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:declines"
SAB_DESC='the split admission does not ask whether the plain compile is proven to match nothing'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5478."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|check_declines\.py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_fact_never_matches(w->cx) == PF_NEVER_NO;'
SAB_AFTER='    (void)w; return true;'
