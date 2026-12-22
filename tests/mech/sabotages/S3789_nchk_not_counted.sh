# S3789 -- [CHECKERS] U2b (lane gfu2b, 2026-12-03): chk_entry makes an entry without counting it in Nfa.nchk: its index names no entry of the checker list, and the INDEX-RANGE invariant at pcrec_build_dfa's entry refuses the build (r153 NCHK-IFF-HALF: the iff's live half is S3796).
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3789
SAB_ID="S3789-nchk-not-counted"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="core"
SAB_DESC='chk_entry makes a checker entry without counting it in Nfa.nchk: the node'\''s index names no checker-list entry and the index-range invariant at pcrec_build_dfa'\''s entry refuses the build (the iff'\''s live half is S3796)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3789."
SAB_REACH_POP="tests/core/product_check.c|a\(\?=bc\)b\?|1"
SAB_COUNT=1
SAB_BEFORE='    const int k = nfa->nchk++;'
SAB_AFTER='    const int k = nfa->nchk; /* SABOTAGE S3789 */'
