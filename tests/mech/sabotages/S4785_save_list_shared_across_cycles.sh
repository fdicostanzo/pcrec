#!/usr/bin/env bash
# S4785 (lane earlyrefuse, 2026-12-21) -- a region takes the previous region's save list even when they are not in one cycle.
#
# WHAT IT BREAKS. Two unrelated linked targets share one save set.
#
# WHERE IT IS SEEN. tests/recursion/bothlinkage.rxt, two linked callees in different cycles (`^(a(?1)?b)(c(?2)?d)(?1)(?2)\1\2$`).
SAB_ID="S4785-save-list-shared-across-cycles"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="harness recursion"
SAB_HARNESS_TARGET="tests/recursion"
SAB_DESC='a region takes the previous region'\''s save list even when they are not in one cycle'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4785."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (prev != i && pcrec_callgraph_same_cycle(v->cg, prev, i)) {'
SAB_AFTER='        if (prev != i && v->rgn_w[prev]) {   /* SABOTAGE S4785 */'
