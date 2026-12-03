# S3782 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): chk_resolve's HOLDS_OUT row is the HOLDS_IN row (the polarity column ignored): a negative lookaround resolves as a positive one.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3782
SAB_ID="S3782-checker-polarity-ignored"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='chk_resolve'\''s HOLDS_OUT row is the HOLDS_IN row (the polarity column ignored): a negative lookaround resolves as a positive one'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3782."
SAB_REACH_POP="tests/core/product_check.c|x\(\?!ab\)\.\.|1"
SAB_COUNT=1
SAB_BEFORE='    [CHK_HOLDS_OUT] = { RS_KEEP, RS_DIE,       RS_DISCHARGE },'
SAB_AFTER='    [CHK_HOLDS_OUT] = { RS_KEEP, RS_DISCHARGE, RS_DIE }, /* SABOTAGE S3782 */'
