#!/usr/bin/env bash
# S5480 (lane caretrm, RM-3; docs/design/caret_scan_design.md) -- the split admission does not ask whether every way to match passes a start anchor.
# Witness: tests/compound/check_declines.py, the named control(s) ^a$.
SAB_ID="S5480-split-fully-anchored-admitted"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:declines"
SAB_DESC='the split admission does not ask whether every way to match passes a start anchor'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5480."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|check_declines\.py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='!pcrec_start_anchor_all(w->root) &&'
SAB_AFTER='true &&'
