# S3998 -- [CHECKERS] U2e-2 R5 (lane u2e2b1, 2026-12-04): the landmark row set emptied
#
# Witness: tests/core/ (product_check.c's facts block, the decline-row
# expectations, and run_core_tests.sh's decline-set rows under the levers).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3998
SAB_ID="S3998-landmark-row-empty"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the `landmark` decline row set emptied (a primed adfa takes landmark-walk; (a), r168 B3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3998."
SAB_REACH_POP='tests/core/run_core_tests.sh|^lever [[]a-z[]][+]@[(][?]<=ab@[)]x[$] landmark-walk|1'
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_LANDMARK]      = { "landmark",      DFACT_PRIMED },'
SAB_AFTER='    [PCREC_DSITE_LANDMARK]      = { "landmark",      0 },   /* SABOTAGE S3998 */'
