# S3801 -- [GRAPH-FORM] U2b r154 (lane gfu2bfix2, 2026-12-03; review r154 UNPLANTED-NETS, the critic's V3): `view_edge` records every edge accept at distance 0: a reverse product state whose pending lookbehind discharges at subject position 0 reports the wrong start there.
#
# Witness: tests/core/product_check.c (core), the reverse lines of the
# negative-lookbehind cases (review r154 verify: 3 lines red). Drilled on a
# scratch copy of the lane's tree (lane gfu2bfix2, 2026-12-03); read the
# current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3801
SAB_ID="S3801-edge-distance-zero"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='view_edge reads every surviving tentative accept at distance 0 instead of its payload'\''s distance: the reverse EDGE ACCEPT reports a wrong start at subject position 0'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3801."
SAB_REACH_POP="tests/core/product_check.c|\(\?<!ab\)c|1"
SAB_COUNT=1
SAB_BEFORE='        int dist = pay_dist(pr, p);'
SAB_AFTER='        int dist = 0 * pay_dist(pr, p); /* SABOTAGE S3801 */'
