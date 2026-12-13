# S3895 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the `product` row applies (by default since U3 step 4; under its lever before) with NO body admission (`(?<=a|^)b` takes the row)
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3895
SAB_ID="S3895-product-admission-dropped"
SAB_FILE="src/parse/ctxnode.c"
SAB_SUITES="core"
SAB_DESC='the `product` row applies (by default since U3 step 4; under its lever before) with NO body admission (`(?<=a|^)b` takes the row)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3895."
SAB_REACH_POP='tests/core/run_core_tests.sh|^\(\?<=a\|\^\)b vm$|1'
SAB_COUNT=1
SAB_BEFORE='    return pcrec_look_product_body_ok(body);'
SAB_AFTER='    return ((void)body, true);   /* SABOTAGE S3895 */'
# re-anchored by u2e2b1 (U2e-2 R3, 2026-12-04): the lever table's readers
# re-anchored by u3flip (U3 step 4a): the gate is the body test alone (S3898 plants the same line the other way)
