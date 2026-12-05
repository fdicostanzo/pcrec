#!/usr/bin/env bash
# S4231 -- [CHECKERS] U2e-2 (d) EDGE-EMIT nets (lane u2e2b5fix, 2026-12-05, r174 CHECKS-3, coordinator plant VIDX): the EDGE table alone repeats each row ncls times on the INDEXED layout (`-fno-premul-table`): edge[state] reads another state's row (440 of 4,374 cells wrong on `(?<!ab)c+`)
# Detector: tests/lookaround/run_product_emit.sh's RESOLVE cells `-fno-premul-table`, `(?<!ab)c+` on `c` from 0 (nomatch where libpcre2 answers 0,1) and `cc` from 1. Since STRUCTURE-1 the spacing rule is one loop (S4172 plants that loop for all three tables); this row plants the EDGE table's call alone, which the twin cells (S4172's detectors) cannot see: positive lookbehinds' edge cells equal the plain accept.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4231
SAB_ID='S4231-edge-table-indexed-rows-repeated'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the EDGE table is emitted with the wide row spacing on the INDEXED layout: edge[state] reads another state row'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4231.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -fno-premul-table -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -qF "RX_DFA_TABLE \"indexed\"" r.c && grep -qF "rx_reverse_is_accepting_at_edge[" r.c && echo REACH-INDEXED-EDGE'
SAB_REACH_EXPECT='REACH-INDEXED-EDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    emit_state_table(c, d, f->repr, pcrec_tbl_type(span, 2),'
SAB_AFTER='    DfaRepr plant_r = *f->repr;   /* SABOTAGE S4231 */
    plant_r.acc_wide = true;
    emit_state_table(c, d, &plant_r, pcrec_tbl_type(span, 2),'
