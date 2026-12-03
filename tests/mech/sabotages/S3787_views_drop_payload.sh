# S3787 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): make_state drops the closure's payload column from the view it interns (graph_form.md §3.2 item 1): states with the same threads but different pending obligations intern as one.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. The payload COMPARE (`pay_same`) is its own
# row, S3793 (r153 PAYCMP-UNPLANTED: linear probing reaches the compare on
# any slot collision, so it is observable without a forced hash collision).
# Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3787
SAB_ID="S3787-views-drop-payload"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='make_state drops the closure payload column from the view it interns: states with the same threads but different pending obligations intern as one, and every successor steps from the empty payload'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3787."
SAB_REACH_POP="tests/core/product_check.c|\(\?:a\(\?=a\{0,3\}b\)\)\*|1"
SAB_COUNT=1
SAB_BEFORE='            vw[v][u].pay    = vb->pay;'
SAB_AFTER='            vw[v][u].pay    = NULL; /* SABOTAGE S3787 */'
