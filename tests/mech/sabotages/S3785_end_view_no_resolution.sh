# S3785 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): closure does not resolve pending obligations at the END view (a lookahead's checker at the subject end is dead): a pending negative lookahead at the end never discharges and the match is lost.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3785
SAB_ID="S3785-end-view-no-resolution"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='closure does not resolve pending obligations at the END view (a lookahead'\''s checker at the subject end is dead): a pending negative lookahead at the end never discharges and the match is lost'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3785."
SAB_REACH_POP="tests/core/product_check.c|\(\?:a\|ab\)\(\?!ab\)|1"
SAB_COUNT=1
SAB_BEFORE='        if (pid != 0 && sd.up_abs) pid = pay_end(sc->pr, pid);'
SAB_AFTER='        /* SABOTAGE S3785: no END resolution */'
