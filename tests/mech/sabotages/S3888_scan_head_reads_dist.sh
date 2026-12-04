# S3888 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the scan-head decline row reads `dist_accepts` instead of `primed`
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3888
SAB_ID="S3888-scan-head-reads-dist"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the scan-head decline row reads `dist_accepts` instead of `primed`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3888."
SAB_REACH_POP='tests/core/product_check.c|CK_PRODUCT|40'
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_SCAN_HEAD]     = { "scan-head",     DFACT_PRIMED },'
SAB_AFTER='    [PCREC_DSITE_SCAN_HEAD]     = { "scan-head",     DFACT_DIST_ACCEPTS },   /* SABOTAGE S3888 */'
