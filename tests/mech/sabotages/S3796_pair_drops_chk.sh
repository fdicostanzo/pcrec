# S3796 -- [GRAPH-FORM] U2b r153 (lane gfu2bfix, 2026-12-03): pcrec_nfa_mark_distances' pair drops its N_CHK to N_EPS (r153 NCHK-IFF-HALF, the LIVE half): a rewrite that loses the checker node while the list keeps its entries meets the iff at pcrec_build_dfa's entry.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Drilled on a scratch copy of the lane's tree
# (lane gfu2bfix, 2026-12-03): 44 lines red then (the header said 43, review r154 S3796-FIGURE); 47 on lane gfu2bfix2's case list (r154), each the iff's internal error.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3796
SAB_ID="S3796-pair-drops-chk"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="core"
SAB_DESC='the mark_distances pair copy turns an N_CHK into N_EPS: the rewritten NFA has nchk > 0 and no checker node, and the NCHK iff at pcrec_build_dfa'\''s entry refuses the build (its live half; S3789 plants the index-range half)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3796."
SAB_REACH_POP="tests/core/product_check.c|pcrec_nfa_mark_distances\(cx, &mn, 0\)|1"
SAB_COUNT=1
SAB_BEFORE='        *q = *o;
'
SAB_AFTER='        *q = *o;
        if (q->k == N_CHK) q->k = N_EPS; /* SABOTAGE S3796 */
'
