#!/usr/bin/env bash
# S5024 (lane classfold, 2026-12-22, K211) -- a class that grows again leaves its old record in the tree, reading the list that now changes.
#
# WHAT IT BREAKS. A branch whose class comes to the old set gets that record, and a fold then takes the changed list for its class: characters of the other branch are accepted.
#
# WHERE IT IS SEEN. tests/altcls/altnf_rules.rxt, the second K211 block (`2yb`, `8yg`). Few lists reach it: 5,000 random ones did not.
SAB_ID="S5024-altnf-grown-list-stays-with-its-record"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='a class that grows again leaves its old record in the tree, reading the list that now changes'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5024."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (own && c->iv == g->set.iv) c->n = -1;
'
SAB_AFTER='    /* SABOTAGE S5024 */
'
