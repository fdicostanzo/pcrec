# S3912 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): COMPLEXITY-3: the projection walk table charges its recorded cells, not the states and edges its per-checker walks visit
#
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3912
SAB_ID="S3912-near-walk-cells-only"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='COMPLEXITY-3: the projection walk table charges its recorded cells, not the states and edges its per-checker walks visit'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3912."
# re-witnessed by lane u3s1 (U3 step 1, ruling R-3): R1 removed the copies witness; the row is the K = 64
# distinct-optional-lookbehind chain (its last link `(?:(?<=xy|q63))?`, then `z`)
SAB_REACH_POP="tests/core/product_check.c|xy.q63\)\)\?\"|1"
SAB_COUNT=1
SAB_BEFORE='    subset_charge(cx, pm, work);'
SAB_AFTER='    (void)work; subset_charge(cx, pm, (long long)np); /* SABOTAGE S3912 */'
