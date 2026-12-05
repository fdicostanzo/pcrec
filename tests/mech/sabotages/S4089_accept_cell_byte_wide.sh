#!/usr/bin/env bash
# S4089 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): the accept cell type is a byte whatever the distance: a distance above 254 wraps
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `x(?=y{300})` on "x" y^300 answers (256,257) where PCRE2 answers (0,1).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4089
SAB_ID='S4089-accept-cell-byte-wide'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the accept cell type is a byte whatever the distance: a distance above 254 wraps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4089.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "x(?=y{300})" && grep -q "static const short rx_forward_is_accepting\[" r.c && echo REACH-SHORT'
SAB_REACH_EXPECT='REACH-SHORT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_tbl_type(span, 2);
}'
SAB_AFTER='    (void)span; return "unsigned char";   /* SABOTAGE S4089 */
}'
