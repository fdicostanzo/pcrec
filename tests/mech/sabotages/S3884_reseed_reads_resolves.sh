# S3884 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the reseed decline row reads `resolves` instead of `primed`
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3884
SAB_ID="S3884-reseed-reads-resolves"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the reseed decline row reads `resolves` instead of `primed`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3884."
SAB_REACH_POP='tests/core/product_check.c|CK_PRODUCT|40'
SAB_COUNT=1
# RE-AIMED 2026-12-10 (lane u3bb, U3 3d-B): the row reads the composite `s0-stale` (DFACT_S0_STALE = primed AND
# NOT s0-fresh); the plant swaps it for `resolves`, red on product_check's `s` letter (the independent s0-fresh
# walk) on every primed machine whose RESOLVES differs from its s0-stale (F-4's four fact-FAILS cases among them).
SAB_BEFORE='    [PCREC_DSITE_RESEED]        = { "reseed",        DFACT_S0_STALE,'
SAB_AFTER='    [PCREC_DSITE_RESEED]        = { "reseed",        DFACT_RESOLVES,   /* SABOTAGE S3884 */'
