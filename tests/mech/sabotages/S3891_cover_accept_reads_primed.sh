# S3891 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the cover-accept decline row reads `primed` instead of `dist_accepts`
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3891
SAB_ID="S3891-cover-accept-reads-primed"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the cover-accept decline row reads `primed` instead of `dist_accepts`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3891."
SAB_REACH_POP='tests/core/product_check.c|CK_PRODUCT|40'
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_COVER_ACCEPT]  = { "cover-accept",  DFACT_DIST_ACCEPTS | DFACT_TAGGED },'
SAB_AFTER='    [PCREC_DSITE_COVER_ACCEPT]  = { "cover-accept",  DFACT_PRIMED | DFACT_TAGGED },   /* SABOTAGE S3891 */'
# re-anchored by u2e2b1 (U2e-2 R7, 2026-12-04): cover-accept's set gained `tagged` (cc_unmarked's hand test)
# narrowed by u2e2b1fix (r170 CHECKSMOVED-1, 2026-12-04): the re-anchor dropped R7's `tagged` too (a
# superset of the row's defect); SAB_AFTER keeps DFACT_TAGGED, so only dist_accepts -> primed is planted
