# S3992 -- [CHECKERS] U2e-2 R3 (lane u2e2b1, 2026-12-04): a lever member without a table row
#
# Witness: tests/core/ (harness_levers_check.py, run by run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3992
SAB_ID="S3992-lever-member-no-row"
SAB_FILE="src/core/internal.h"
SAB_SUITES="core"
SAB_DESC='a PcrecHarnessOptions member added with no harness_levers.def row (the structural check)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3992."
SAB_REACH_POP='tests/core/run_core_tests.sh|harness_levers_check[.]py|1'
SAB_COUNT=1
SAB_BEFORE='    unsigned product : 1;'
SAB_AFTER='    unsigned product : 1; unsigned planted_s3992 : 1;   /* SABOTAGE S3992 */'
# re-anchored by u2e2b6 (U2e-2 (f), 2026-12-05): `product_emit` deleted; the plant now rides `product`
