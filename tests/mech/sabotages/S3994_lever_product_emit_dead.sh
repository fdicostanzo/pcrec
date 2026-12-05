# S3994 -- [CHECKERS] U2e-2 R3 (lane u2e2b1, 2026-12-04): a lever row with no reader
#
# Witness: tests/core/ (harness_levers_check.py, run by run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3994
SAB_ID="S3994-lever-product-emit-dead"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="core"
SAB_DESC='the one reader of `product-emit` removed, its row left (the dead-lever arm, r168b F2)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3994."
SAB_REACH_POP='tests/core/run_core_tests.sh|harness_levers_check[.]py|1'
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_PRODUCT_EMIT))'
SAB_AFTER='    if (false)   /* SABOTAGE S3994 (the dead-lever arm) */'
