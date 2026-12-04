# S3866 -- [CHECKERS] U2d (lane u2d, 2026-12-03): the RESOLVE twin keeps every entry, not the tentatives only (rev 1's form): answer-identical and larger, caught by the exact reverse count pins
#
# Its net IS the exact pin (keep-all is answer-identical and phase-consistent, so no
# structural clause can see it, r162 CHECKS-5): the pin moves with ANY change of the
# RESOLVE form (§3.11's counter-range PLAN row, a dead-state convention), and a re-pin
# there must re-drill this row.
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3866
SAB_ID="S3866-twin-keeps-all"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the RESOLVE twin keeps every entry, not the tentatives only (rev 1'"'"'s form): answer-identical and larger, caught by the exact reverse count pins'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3866."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\{64\}\)b\*|1"
SAB_COUNT=1
SAB_BEFORE='            if (nfa->st[o->list[i]].k == N_ACCEPT) {'
SAB_AFTER='            if (1) { /* SABOTAGE S3866 */'
