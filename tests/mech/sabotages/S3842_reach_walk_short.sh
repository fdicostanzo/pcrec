# S3842 -- [CHECKERS] U2c-3 (lane u2c3, 2026-12-03): the projection walk table stops one byte short of the checker reach (depth < w - 1): a component whose N_CHK lies exactly w - 1 bytes ahead is reset early
#
# Witness: tests/core/product_check.c (vs libpcre2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3842
SAB_ID="S3842-reach-walk-short"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the projection walk table stops one byte short of the checker reach (depth < w - 1): a component whose N_CHK lies exactly w - 1 bytes ahead is reset early'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3842."
SAB_REACH_POP="tests/core/product_check.c|\(\?:ab\(\?<=ab\)\)\{3\}|1"
SAB_COUNT=1
SAB_BEFORE='        for (int depth = 0; nl > 0 && depth < w; depth++) {'
SAB_AFTER='        for (int depth = 0; nl > 0 && depth < w - 1; depth++) { /* SABOTAGE S3842 */'
