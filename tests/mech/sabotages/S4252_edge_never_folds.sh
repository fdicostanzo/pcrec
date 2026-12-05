#!/usr/bin/env bash
# S4252 -- [CHECKERS] U2e-2 r174 STRUCTURE-2 (lane u2e2b6, 2026-12-05): the EDGE fold never fires, so a positive-only form emits an edge table equal to its accept table (size and compile cost, no answer moves)
# Detector: tests/lookaround/run_product_emit.sh's EDGE_FOLDS row (`[ab]+(?<=ab)$` must carry the twin table and no edge table).
# ACTUAL red cells: RED_CELLS_PENDING
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4252
SAB_ID='S4252-edge-never-folds'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the edge fold never fires: a positive-only resolves form carries an edge table equal to its accept table'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4252.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "[ab]+(?<=ab)$" && grep -qF "rx_reverse_twin[" r.c && ! grep -qF "rx_reverse_is_accepting_at_edge[" r.c && echo REACH-FOLD'
SAB_REACH_EXPECT='REACH-FOLD'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    f->edge_is_acc = f->resolves && fold_edge(d);'
SAB_AFTER='    f->edge_is_acc = false;   /* SABOTAGE S4252 */ (void)fold_edge;'
