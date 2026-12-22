#!/usr/bin/env bash
# S4936 (lane eqclass, 2026-12-22, K203) -- a class never finds its record, so no two classes are equal.
#
# WHAT IT BREAKS. Folds and factorings are lost, never an answer.
#
# WHERE IT IS SEEN. tests/altcls/run_altcls_tests.sh (the stamps).
SAB_ID="S4936-altnf-class-record-never-found"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="altcls"
SAB_DESC='a class never finds its record, so no two classes are equal'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4936."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (e->h != h || e->n != n) continue;'
SAB_AFTER='        if (e->h != h || e->n != n || h == e->h) continue;   /* SABOTAGE S4936 */'
