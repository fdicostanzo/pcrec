# S3906 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): CHECKS-1: the scan-edge pass does not count the start-index column rows past 0 as roots (in-degree, seed targets), so a column target can be folded into a chain and dropped
#
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3906
SAB_ID="S3906-scanedge-seedcol-not-roots"
SAB_FILE="src/opt/scanedge.c"
SAB_SUITES="core"
SAB_DESC='CHECKS-1: the scan-edge pass does not count the start-index column rows past 0 as roots (in-degree, seed targets), so a column target can be folded into a chain and dropped'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3906."
SAB_REACH_POP="tests/core/product_check.c|b\*\?\(\?<!aab\{1,2\}\)c|1"
SAB_COUNT=1
SAB_BEFORE='        if (t >= 0 && t < d->n) { indeg[t]++; if (t != d->s0) seedtgt[t] = true; }'
SAB_AFTER='        (void)t; /* SABOTAGE S3906 */'
