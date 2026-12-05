#!/usr/bin/env bash
# S4251 -- [CHECKERS] U2e-2 r174 STRUCTURE-2 (lane u2e2b6, 2026-12-05): the EDGE fold fires on every resolves form, so a negative lookbehind loses its edge table and its floor-0 edge record
# Detector: tests/lookaround/run_product_emit.sh (product_edge.rxt's answers and its edge-table REACH; the RESOLVE edge cells).
# ACTUAL red cells: RED_CELLS_PENDING
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4251
SAB_ID='S4251-edge-always-folds'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the edge fold ignores the cells: every resolves form drops its edge table and record'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4251.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -qF "rx_reverse_is_accepting_at_edge[reverse_state]" r.c && echo REACH-EDGE-KEPT'
SAB_REACH_EXPECT='REACH-EDGE-KEPT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (acc_edge_cell(d, i) != acc_cell(d, i)) return false;'
SAB_AFTER='        if (0) return false;   /* SABOTAGE S4251 */'
