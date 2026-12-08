# S3898 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the `product` row applies WITHOUT its test-only lever: every default compile of an admitted body takes it
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3898
SAB_ID="S3898-product-lever-ungated"
SAB_FILE="src/parse/ctxnode.c"
SAB_SUITES="core"
SAB_DESC='the `product` row applies WITHOUT its test-only lever: every default compile of an admitted body takes it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3898."
# re-aimed by u3s2 (U3 step 2): the lever-off row became the deny row (lever + deny
# vs the public binary's default artifact: an ungated row makes the default a DFA artifact)
SAB_REACH_POP='tests/core/run_core_tests.sh|lever-deny|1'
SAB_COUNT=1
SAB_BEFORE='    return pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_PRODUCT) &&'
SAB_AFTER='    return (void)cx, true &&   /* SABOTAGE S3898 */'
# re-anchored by u2e2b1 (U2e-2 R3, 2026-12-04): the lever table's readers
