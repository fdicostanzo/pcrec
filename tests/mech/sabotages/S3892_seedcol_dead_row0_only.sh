# S3892 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the dead-start column reader scans the start-index column's row 0 only (the pre-U2e `s1u[]` reading)
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3892
SAB_ID="S3892-seedcol-dead-row0-only"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the dead-start column reader scans the start-index column'"'"'s row 0 only (the pre-U2e `s1u[]` reading)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3892."
SAB_REACH_POP='tests/core/product_check.c|CK_PRODUCT|40'
SAB_COUNT=1
SAB_BEFORE='    for (int row = 0; row < d->nprime; row++)'
SAB_AFTER='    for (int row = 0; row < 1; row++)   /* SABOTAGE S3892 (re-anchored u2efix: the reader loops rows through seed_cell) */'
