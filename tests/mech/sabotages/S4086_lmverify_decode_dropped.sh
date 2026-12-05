#!/usr/bin/env bash
# S4086 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): the landmark VERIFY scan alone never decodes its last accept (the search scans keep theirs)
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `[a-z]+@(?=x\n)x$` on "ab@x\n" answers (0,5) where PCRE2 answers (0,4).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4086
SAB_ID='S4086-lmverify-decode-dropped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the landmark VERIFY scan alone never decodes its last accept (the search scans keep theirs)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4086.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "[a-z]+@(?=x\\n)x$" && grep -q "accept_cell = rx_lmverify_accepts(" r.c && grep -A6 "accept_cell = rx_lmverify_accepts(" r.c | grep -q "last_accept_position -= forward_accept_value - 1;" && echo REACH-LMVERIFY'
SAB_REACH_EXPECT='REACH-LMVERIFY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='static void avk_scan_close_dist(StrBuf *c, const DfaForm *f)
{'
SAB_AFTER='static void avk_scan_close_dist(StrBuf *c, const DfaForm *f)
{
    if (f->dir == &dfa_dir_lmverify) return;   /* SABOTAGE S4086 */'
