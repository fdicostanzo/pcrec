# S3792 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03), r147 NEXT-PROSE: the
# retry row becomes OPTIONAL with no `next` (the one bit `optional` and
# `next` both state, now disagreeing). pcrec_build_min_dfa's entry check
# refuses the build; the retry machine of every product_check case fails.
#
# Witness: tests/core/product_check.c (core). Read the current figure from:
#   bash tests/mech/run_sabotage_matrix.sh S3792
SAB_ID="S3792-build-site-next-iff-optional"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="core"
SAB_DESC="the retry build-site row is optional with no decline prose (next NULL): the entry check (next set iff optional, r147 NEXT-PROSE) refuses every retry build"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3792."
SAB_REACH_POP="tests/core/product_check.c|pcrec_build_min_dfa\(cx, &pcrec_bs_retry, fn, ne, fn->anch_start\)|1"
SAB_COUNT=1
SAB_BEFORE='    { "retry", LIM_TABLE, LIM_CELLS, true, false, false, NULL, true };'
SAB_AFTER='    { "retry", LIM_TABLE, LIM_CELLS, true, false, true, NULL, true };   /* SABOTAGE S3792 */'
