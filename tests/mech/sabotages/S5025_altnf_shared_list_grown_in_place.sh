#!/usr/bin/env bash
# S5025 (lane classfold, 2026-12-22, K211) -- a class that another position came to as well grows in the list they share.
#
# WHAT IT BREAKS. The record is retired while the other position still has it, so a fold takes nothing, or the wrong intervals, for that class.
#
# WHERE IT IS SEEN. tests/altcls/altnf_rules.rxt, the first K211 block (`6ye`).
SAB_ID="S5025-altnf-shared-list-grown-in-place"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='a class that another position came to as well grows in the list they share'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5025."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        c->grow = g;
'
SAB_AFTER='        if (!c->grow) c->grow = g;   /* SABOTAGE S5025 */
'
