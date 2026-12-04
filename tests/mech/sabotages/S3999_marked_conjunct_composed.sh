# S3999 -- [CHECKERS] U2e-2 R5 (lane u2e2b1, 2026-12-04): the composed plant: (1) reduced and the (2) conjunct removed
#
# Witness: tests/core/ (product_check.c's facts block, the decline-row
# expectations, and run_core_tests.sh's decline-set rows under the levers).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3999
SAB_ID="S3999-marked-conjunct-composed"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='COMPOSED ((g)(2), r168 B2): rev-end set reduced to `resolves` AND the marked build erasure conjunct removed (the swap reaches a product artifact); the conjunct removed ALONE is green (documented redundancy behind (1))'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3999."
SAB_REACH_POP='tests/core/run_core_tests.sh|^lever ab[(][?]=cd[)][[]cd\\n[]][+][$] - 0|1'
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_PRIMED | DFACT_RESOLVES },'
SAB_AFTER='    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_RESOLVES },   /* SABOTAGE S3999 (1 of 2) */'
SAB_FILE2="src/core/compile.c"
SAB_BEFORE2='    if (nfa->erased & ~accepted) return false;'
SAB_AFTER2='    (void)accepted;   /* SABOTAGE S3999 (2 of 2) */'
SAB_COUNT2=1
