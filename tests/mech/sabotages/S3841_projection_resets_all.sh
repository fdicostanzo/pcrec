# S3841 -- [CHECKERS] U2c-3 (lane u2c3, 2026-12-03): the projection ignores the walk table and resets EVERY bounded consumed-side component to its start, including those an entry of the state still reaches within the checker reach
#
# Witness: tests/core/product_check.c (vs libpcre2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3841
SAB_ID="S3841-projection-resets-all"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the projection ignores the walk table and resets EVERY bounded consumed-side component to its start, including those an entry of the state still reaches within the checker reach'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3841."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\)c|1"
SAB_COUNT=1
SAB_BEFORE='        if (pr->wslot[t[i]] < 0 || pr->keep[t[i]] == pr->keepgen) {'
SAB_AFTER='        if (pr->wslot[t[i]] < 0) { /* SABOTAGE S3841 */'
