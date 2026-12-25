# S3839 -- [CHECKERS] U2c-3 (lane u2c3, 2026-12-03): every row of the start-index column is built from the start tuple (row 0): a search from a nonzero start position, and a reverse scan from a nonzero end, ignore the bytes before it
#
# Witness: tests/core/product_check.c (vs libpcre2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3839
SAB_ID="S3839-priming-row-zero"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='every row of the start-index column is built from the start tuple (row 0): a search from a nonzero start position, and a reverse scan from a nonzero end, ignore the bytes before it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3839."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\)c|1"
SAB_COUNT=1
SAB_BEFORE='            int g = gchk_of_dense(sc.pr, pt->tup + (size_t)r * (size_t)pt->ncons);'
SAB_AFTER='            int g = ((void)gchk_of_dense, 0); /* SABOTAGE S3839 */'
