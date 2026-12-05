#!/usr/bin/env bash
# S4120 -- [CHECKERS] U2e-2 (c) fix lane u2e2b3cfix (r172 CHECKS-1, 2026-12-04): `att_record` drops the accept distance, recording every ENG_ATTEMPT accept at the scan position (the dist cell's `- (cell - 1)` never written)
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `^a(?=bc)` on "abc" answers (0,3) where PCRE2 answers (0,1).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4120
SAB_ID='S4120-attempt-record-drops-distance'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='att_record drops the accept distance: every ENG_ATTEMPT accept is recorded at the scan position'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4120.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "^a(?=bc)" && grep -q "last_accept_position = scan_position - 2;" r.c && echo REACH-ATTRECORD'
SAB_REACH_EXPECT='REACH-ATTRECORD'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!avk->dist || cell == 1)
        pcrec_sb_printf(c, "%slast_accept_position = scan_position;\n", ind);'
SAB_AFTER='    if (1)   /* SABOTAGE S4120 */
        pcrec_sb_printf(c, "%slast_accept_position = scan_position;\n", ind);'
