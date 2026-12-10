# S4000 -- [CHECKERS] U2e-2 R5 (lane u2e2b1, 2026-12-04): the landmark gate call deleted
#
# Witness: tests/core/ (product_check.c's facts block, the decline-row
# expectations, and run_core_tests.sh's decline-set rows under the levers).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4000
SAB_ID="S4000-landmark-gate-call-deleted"
SAB_FILE="src/gen/lmwalk.c"
SAB_SUITES="core"
SAB_DESC='the `landmark` decline call deleted from pcrec_lmwalk_admits ((i) deletion plant; the start-readers census: every site asked once)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4000."
SAB_REACH_POP='tests/core/run_core_tests.sh|start_readers_check[.]py|1'
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_dfa_site_declines(&cx->job->adfa, PCREC_DSITE_LANDMARK)) return false;'
SAB_AFTER='    /* SABOTAGE S4000: the landmark decline call deleted */'
