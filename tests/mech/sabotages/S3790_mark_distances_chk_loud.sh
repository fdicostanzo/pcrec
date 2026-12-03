# S3790 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): pcrec_nfa_mark_distances refuses an N_CHK again (stage A's loud arm restored as an overflow): the marked walk over a checker-bearing NFA fails.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3790
SAB_ID="S3790-mark-distances-chk-loud"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="core"
SAB_DESC='pcrec_nfa_mark_distances refuses an N_CHK again (stage A'\''s loud arm restored as an overflow): the marked walk over a checker-bearing NFA fails'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3790."
SAB_REACH_POP="tests/core/product_check.c|pcrec_nfa_mark_distances\(cx, &mn, 0\)|1"
SAB_COUNT=1
SAB_BEFORE='         * record (`pcrec_build_nfa`'"'"'s tails test), not by this walk. */'
SAB_AFTER='         * record (`pcrec_build_nfa`'"'"'s tails test), not by this walk. */
        if (o->k == N_CHK) return -1; /* SABOTAGE S3790 */'
