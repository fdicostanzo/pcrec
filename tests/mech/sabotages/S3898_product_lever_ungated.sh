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
SAB_REACH_POP='tests/core/run_core_tests.sh|lever-off|1'
SAB_COUNT=1
SAB_BEFORE='    return h && h->product && pcrec_look_product_body_ok(body);'
SAB_AFTER='    (void)h; return pcrec_look_product_body_ok(body);   /* SABOTAGE S3898 */'
