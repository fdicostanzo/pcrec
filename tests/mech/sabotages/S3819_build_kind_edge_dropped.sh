# S3819 -- [GRAPH-FORM] U2c-1 BUILD-KIND-ROW (lane u2c1, 2026-12-03; r155 COST-4): the product-upcoming build kind's `edge` column is false, so a reverse product with an upcoming-side checker (a lookbehind, read right to left) carries no EDGE ACCEPT (r153 REV-EDGE).
#
# Witness: tests/core/product_check.c (core), the reverse lines of the lookbehind cases. Drilled on
# lane u2c1's tree: product_check 300 passed, 9 failed (pinned 309).
# Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3819
SAB_ID="S3819-build-kind-edge-dropped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the product-upcoming build kind'\''s edge column is false: a reverse product'\''s views lose the EDGE ACCEPT and a lookbehind discharging at subject position 0 reports no start there'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3819."
SAB_REACH_POP="tests/core/product_check.c|\(\?<!ab\)c|1"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      ACC_NO_NEW,     true,  true  },'
SAB_AFTER='      ACC_NO_NEW,     false, true  }, /* SABOTAGE S3819 */'
