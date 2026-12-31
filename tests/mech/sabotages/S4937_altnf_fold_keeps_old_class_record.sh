#!/usr/bin/env bash
# S4937 (lane eqclass, 2026-12-22, K203) -- a folded position gets the record of another class.
#
# WHAT IT BREAKS. The folded position counts as equal to the class of its first interval, so a later branch is dropped or factored on a set that is not there.
#
# WHERE IT IS SEEN. tests/altcls/altnf_rules.rxt and the rest of the .rxt corpus.
SAB_ID="S4937-altnf-fold-keeps-old-class-record"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='a folded position gets the record of another class'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4937."
SAB_EXPECT=DETECTED
SAB_COUNT=1
# Re-aimed by lane classfold (K211): the record is now renewed once a pass (`anf_settle`), and the old one is retired, so it cannot be kept.
SAB_BEFORE='        AnfCls *c = anf_cls_of(r, g->set.iv, g->set.n);'
SAB_AFTER='        AnfCls *c = anf_cls_of(r, g->set.iv, 1);   /* SABOTAGE S4937 */'
