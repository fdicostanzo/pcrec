#!/usr/bin/env bash
# S4085 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): the forward scan never decodes its last accept: the scan reports the ACCEPTING position, not the match end `adist` bytes back
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `bar(?=baz)` on "barbaz" answers (3,6) where PCRE2 answers (0,3).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4085
SAB_ID='S4085-forward-decode-dropped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the forward scan never decodes its last accept: the scan reports the ACCEPTING position, not the match end `adist` bytes back'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4085.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "bar(?=baz)" && grep -q "last_accept_position -= forward_accept_value - 1;" r.c && echo REACH-DECODE'
SAB_REACH_EXPECT='REACH-DECODE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%sif (%s != (size_t)-1) %s -= %s - 1;\n", f->dir->ind,
              f->dir->recv, f->dir->recv, f->accv);'
SAB_AFTER='    (void)c; (void)f;   /* SABOTAGE S4085 */'
