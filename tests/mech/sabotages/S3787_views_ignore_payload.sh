# S3787 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): view_same ignores the payload column (graph_form.md §3.2 item 1's dedup in intern): two states with the same threads but different pending obligations intern as one.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3787
SAB_ID="S3787-views-ignore-payload"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='view_same ignores the payload column (graph_form.md §3.2 item 1'\''s dedup in intern): two states with the same threads but different pending obligations intern as one'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3787."
SAB_REACH_POP="tests/core/product_check.c|\(\?:a\(\?=a\{0,3\}b\)\)\*|1"
SAB_COUNT=1
SAB_BEFORE='           pay_same(a, b);'
SAB_AFTER='           true; /* SABOTAGE S3787 */'
