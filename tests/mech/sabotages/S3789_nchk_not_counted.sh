# S3789 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): nfa_chk writes an N_CHK without counting it in Nfa.nchk: the NCHK invariant at pcrec_build_dfa's entry (r147 NCHK-UNCHECKED) refuses the build.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3789
SAB_ID="S3789-nchk-not-counted"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="core"
SAB_DESC='nfa_chk writes an N_CHK without counting it in Nfa.nchk: the NCHK invariant at pcrec_build_dfa'\''s entry (r147 NCHK-UNCHECKED) refuses the build'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3789."
SAB_REACH_POP="tests/core/product_check.c|a\(\?=bc\)b\?|1"
SAB_COUNT=1
SAB_BEFORE='    st->chk = nfa->nchk++;'
SAB_AFTER='    st->chk = nfa->nchk; /* SABOTAGE S3789 */'
