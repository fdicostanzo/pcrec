# S3890 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the cover-entry decline row reads `resolves` instead of `primed`
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3890
SAB_ID="S3890-cover-entry-reads-resolves"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the cover-entry decline row reads `resolves` instead of `primed`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3890."
SAB_REACH_POP='tests/core/product_check.c|CK_PRODUCT|40'
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_COVER_ENTRY]   = { "cover-entry",   DFACT_PRIMED },'
SAB_AFTER='    [PCREC_DSITE_COVER_ENTRY]   = { "cover-entry",   DFACT_RESOLVES },   /* SABOTAGE S3890 */'
