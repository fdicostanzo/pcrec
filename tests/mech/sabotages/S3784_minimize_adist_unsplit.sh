# S3784 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03; re-aimed by lane gfu2bfix2, 2026-12-03, r154 ACCEPT-TWO-HOMES): the ONE accept order (pcrec_dfa_view's `pcrec_dview_accept_cmp`, src/core/internal.h) ignores `adist` (graph_form.md §3.2 item 5): states equal in accept but not in the reported distance are one output to the intern table AND to the minimizer's initial partition, and the search answers a different match end.
#
# Re-aimed: the minimizer's hand-keyed adist loop this row first planted is
# gone (r154 ACCEPT-TWO-HOMES: one exported order read by `view_same` and
# the partition); its one home is this compare. S3800 plants the
# minimizer-only half (its run boundary keyed on `accept` alone).
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3784
SAB_ID="S3784-minimize-adist-unsplit"
SAB_FILE="src/core/internal.h"
SAB_SUITES="core"
SAB_DESC='the one accept order (pcrec_dview_accept_cmp) ignores adist: states equal in accept but not in the reported distance are one output to the intern table and to the minimizer'\''s initial partition, so a product machine answers a different match end'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3784."
SAB_REACH_POP="tests/core/product_check.c|a\+\?\(\?=a\?b\)|1"
SAB_COUNT=1
SAB_BEFORE='    if (a->adist != b->adist) return a->adist < b->adist ? -1 : 1;'
SAB_AFTER='    /* SABOTAGE S3784: adist not compared */'
