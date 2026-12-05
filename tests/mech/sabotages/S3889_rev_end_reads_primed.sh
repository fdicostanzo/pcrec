# S3889 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the rev-end decline row reads `primed` instead of `resolves`
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3889
SAB_ID="S3889-rev-end-reads-primed"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the rev-end decline row reads `primed` instead of `resolves`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3889."
SAB_REACH_POP='tests/core/product_check.c|CK_PRODUCT|40'
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_PRIMED | DFACT_RESOLVES },'
SAB_AFTER='    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_PRIMED },   /* SABOTAGE S3889 */'
# re-anchored by u2e2b1 (U2e-2 R5, 2026-12-04): the row is a fact SET; the plant drops `resolves` (set reduced to `primed`)
