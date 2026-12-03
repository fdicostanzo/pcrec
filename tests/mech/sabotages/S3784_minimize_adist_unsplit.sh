# S3784 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): the minimizer's initial partition does not split on adist (graph_form.md §3.2 item 5): states equal in accept but not in the reported distance merge, and the minimized search answers a different match end than the unminimized one.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3784
SAB_ID="S3784-minimize-adist-unsplit"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="core"
SAB_DESC='the minimizer'\''s initial partition does not split on adist (graph_form.md §3.2 item 5): states equal in accept but not in the reported distance merge, and the minimized search answers a different match end than the unminimized one'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3784."
SAB_REACH_POP="tests/core/product_check.c|a\+\?\(\?=a\?b\)|1"
SAB_COUNT=1
SAB_BEFORE='            if (v) { byv[2 * k] = v; byv[2 * k + 1] = i; k++; }'
SAB_AFTER='            (void)v; /* SABOTAGE S3784: no adist split */'
