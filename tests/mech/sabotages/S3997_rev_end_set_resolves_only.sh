# S3997 -- [CHECKERS] U2e-2 R5 (lane u2e2b1, 2026-12-04): rev-end set reduced to resolves
#
# Witness: tests/core/ (product_check.c's facts block, the decline-row
# expectations, and run_core_tests.sh's decline-set rows under the levers).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3997
SAB_ID="S3997-rev-end-set-resolves-only"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='rev-end decline set reduced to `resolves` (a primed lookahead-only rdfa takes rev-end; (g)(1))'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3997."
SAB_REACH_POP='tests/core/run_core_tests.sh|^lever x[(][?]=a\\n[)]a[$] rev-end|1'
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_PRIMED },'
SAB_AFTER='    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_RESOLVES },   /* SABOTAGE S3997 */'
# re-anchored by u2e2b6 (r174 GENERAL-4, 2026-12-05): rev-end's set is `primed` alone (the `resolves` member deleted); the plant still REPLACES it by `resolves`
