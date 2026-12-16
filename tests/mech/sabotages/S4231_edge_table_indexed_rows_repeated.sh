#!/usr/bin/env bash
# S4231 -- [CHECKERS] U2e-2 (d) EDGE-EMIT nets (lane u2e2b5fix, 2026-12-05, r174 CHECKS-3, coordinator plant VIDX): the EDGE table alone repeats each row ncls times on the INDEXED layout (`--harness=no-premul-table`): edge[state] reads another state's row (440 of 4,374 cells wrong on `(?<!ab)c+`)
# Detector: tests/lookaround/run_product_emit.sh's RESOLVE cells `--harness=no-premul-table`, `(?<!ab)c+` on `c` from 0 (nomatch where libpcre2 answers 0,1) and `cc` from 1. Since STRUCTURE-1 the spacing rule is one loop (S4172 plants that loop for all three tables); this row plants the EDGE table's call alone, which the twin cells (S4172's detectors) cannot see: positive lookbehinds' edge cells equal the plain accept.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4231
SAB_ID='S4231-edge-table-indexed-rows-repeated'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the EDGE table is emitted with the wide row spacing on the INDEXED layout: edge[state] reads another state row'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4231.'
SAB_REACH='"$TREE/build/pcrec-harness" --engine=dfa --harness=no-premul-table -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -qF "RX_DFA_TABLE \"indexed\"" r.c && grep -qF "rx_reverse_is_accepting_at_edge[" r.c && echo REACH-INDEXED-EDGE'
SAB_REACH_EXPECT='REACH-INDEXED-EDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    emit_state_table(c, f, pcrec_tbl_type(span, 2),'
SAB_AFTER='    DfaRepr plant_r = *f->repr;   /* SABOTAGE S4231 */
    plant_r.acc_wide = true;
    DfaForm plant_f = *f;
    plant_f.repr = &plant_r;
    emit_state_table(c, &plant_f, pcrec_tbl_type(span, 2),'
# re-anchored by u2e2b6fix (r175, 2026-12-05): the per-state table loop takes the FORM (StateCellFn(const DfaForm *, int)); the plant is unchanged in effect
