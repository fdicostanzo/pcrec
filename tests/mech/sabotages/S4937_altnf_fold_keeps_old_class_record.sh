#!/usr/bin/env bash
# S4937 (lane eqclass, 2026-12-22, K203) -- a fold leaves the position its old class record.
#
# WHAT IT BREAKS. The folded position still counts as equal to the class it held before the union, so a later branch is dropped or factored on a set that is not there.
#
# WHERE IT IS SEEN. tests/altcls/altnf_rules.rxt and the rest of the .rxt corpus.
SAB_ID="S4937-altnf-fold-keeps-old-class-record"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="harness"
SAB_DESC='a fold leaves the position its old class record'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4937."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                b[into].cl[p] = anf_cls_of(r, b[into].pos[p]);'
SAB_AFTER='                /* SABOTAGE S4937: the record is not renewed */'
