# S3793 -- [GRAPH-FORM] U2b r153 (lane gfu2bfix, 2026-12-03): view_same's payload compare answers EQUAL (r153 PAYCMP-UNPLANTED, the coordinator's V1): two views with the same threads and different pending obligations intern as one on a slot collision (linear probing reaches the compare on any slot collision, not only a hash collision).
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Drilled on a scratch copy of the lane's tree
# (lane gfu2bfix, 2026-12-03): 5 lines red, on (?:a(?=[ab]{4}c)|b(?=[ab]{3}a))+ (search, unminimized, marked) and a(?=[ab]{6}c).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3793
SAB_ID="S3793-pay-compare-equal"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='pay_same answers equal for every pair of views: under linear probing two views with the same threads and different pending obligations that share a probe slot intern as one state'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3793."
SAB_REACH_POP="tests/core/product_check.c|a\(\?=\[ab\]\{6\}c\)|1"
SAB_COUNT=1
SAB_BEFORE='    if (!a->pay && !b->pay) return true;'
SAB_AFTER='    return true; /* SABOTAGE S3793 */'
