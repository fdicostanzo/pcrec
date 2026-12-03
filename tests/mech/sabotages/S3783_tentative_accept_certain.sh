# S3783 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): acc_effect's ADMIT row makes a thread with a pending obligation a CERTAIN accept: a lookahead's match is reported before its checker resolves.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3783
SAB_ID="S3783-tentative-accept-certain"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='acc_effect'\''s ADMIT row makes a thread with a pending obligation a CERTAIN accept: a lookahead'\''s match is reported before its checker resolves'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3783."
SAB_REACH_POP="tests/core/product_check.c|a\(\?=bc\)b\?|1"
SAB_COUNT=1
SAB_BEFORE='    [ACC_ADMIT]      = { { { AE_CERTAIN_GO, AE_TENTATIVE }, { AE_CERTAIN_STOP, AE_TENTATIVE } }, false },'
SAB_AFTER='    [ACC_ADMIT]      = { { { AE_CERTAIN_GO, AE_CERTAIN_GO }, { AE_CERTAIN_STOP, AE_CERTAIN_STOP } }, false }, /* SABOTAGE S3783 */'
