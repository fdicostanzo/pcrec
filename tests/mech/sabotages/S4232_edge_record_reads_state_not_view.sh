#!/usr/bin/env bash
# S4232 -- [CHECKERS] U2e-2 (d) EDGE-EMIT nets (lane u2e2b5fix, 2026-12-05, r174 CHECKS-4, coordinator plant VSRC): the edge record reads the walk's STATE variable, not the VIEW state (`f->src`) on a viewed form
# Detector: tests/lookaround/run_product_emit.sh's RESOLVE cell `(?<!ab)c*\z` on the EMPTY subject from 0 (expected 0,0). The plant is red on only three cells in the whole population, all at position 0 where the view position IS 0 (`(?<!b\n)c*$` on "" and "\n", `(?<!ab)c*\z` on ""): a regeneration that dropped the empty subject would lose it silently, so the cell is named here.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4232
SAB_ID='S4232-edge-record-reads-state-not-view'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the edge record indexes the table with the walk state, not the position view state'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4232.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c*\\z" && grep -qF "rx_reverse_is_accepting_at_edge[reverse_view_state]" r.c && echo REACH-VIEWED-EDGE'
SAB_REACH_EXPECT='REACH-VIEWED-EDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='               dfa_fragf(f->cx, "%s_%s_is_accepting_at_edge[%s]", f->p, f->dir->c.name,
                         f->src),'
SAB_AFTER='               dfa_fragf(f->cx, "%s_%s_is_accepting_at_edge[%s]", f->p, f->dir->c.name,
                         f->dir->statev),   /* SABOTAGE S4232 */'
