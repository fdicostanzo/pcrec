# S3799 -- [GRAPH-FORM] U2b r154 (lane gfu2bfix2, 2026-12-03): the ONE accept order (`pcrec_dview_accept_cmp`, src/core/internal.h) ignores the reverse product's EDGE ACCEPT (r154 EDGE-MIN-UNWITNESSED, S3784's sibling for `edge`): two reverse states equal in transitions, `accept` and `adist` but not in their edge read merge, and the reverse machine undershoots a true start at subject position 0.
#
# Minimizer-only by construction (r155 ACCEPT-1: `view_edge` derives `edge`
# from list/pay/accept/adist, so views equal in those are equal in `edge`;
# the intern half is not a separate edge plant). Witness:
# tests/core/product_check.c (core), the case
# `(?<!ab)xc|(?<=[^b]|[^a]b)yc|c` / `abcxy` (review r154's edgecol witness,
# whose `|c` branch makes the merge miss a TRUE start the reverse line
# reads). Drilled on a scratch copy of the lane's tree (lane gfu2bfix2,
# 2026-12-03); read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3799
SAB_ID="S3799-accept-order-no-edge"
SAB_FILE="src/core/internal.h"
SAB_SUITES="core"
SAB_DESC='the one accept order (pcrec_dview_accept_cmp) ignores the EDGE ACCEPT: reverse product states that differ only in what they accept at subject position 0 merge, and the reverse machine misses a start there'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3799."
SAB_REACH_POP="tests/core/product_check.c|\(\?<!ab\)xc\|\(\?<=\[\^b\]\|\[\^a\]b\)yc\|c|1"
SAB_COUNT=1
SAB_BEFORE='    if (a->edge != b->edge) return a->edge < b->edge ? -1 : 1;'
SAB_AFTER='    /* SABOTAGE S3799: edge not compared */'
