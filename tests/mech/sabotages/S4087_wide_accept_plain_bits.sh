#!/usr/bin/env bash
# S4087 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): the by-class wide accept table is written as accept BITS: a class view with a distance reads as an accept at the scan position
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `abcd\b|ab(?=cd)d*` on "abcda" answers no match where PCRE2 answers (0,2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4087
SAB_ID='S4087-wide-accept-plain-bits'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the by-class wide accept table is written as accept BITS: a class view with a distance reads as an accept at the scan position'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4087.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "abcd\\b|ab(?=cd)d*" && grep -q "rx_forward_is_accepting_by_class\[" r.c && echo REACH-WIDE'
SAB_REACH_EXPECT='REACH-WIDE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_sb_printf(c, " %d,", accw_cell(d, i, cl));'
SAB_AFTER='            pcrec_sb_printf(c, " %d,", accw_cell(d, i, cl) != 0);   /* SABOTAGE S4087 */'
