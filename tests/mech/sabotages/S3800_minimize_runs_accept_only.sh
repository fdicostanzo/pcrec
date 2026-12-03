# S3800 -- [GRAPH-FORM] U2b r154 (lane gfu2bfix2, 2026-12-03): the minimizer's initial partition groups its sorted keys by `accept` ALONE (review r154's V2, the minimizer-only half of the accept family; r154 ACCEPT-TWO-HOMES's defect class: a hand-keyed copy of the one order that forgets a member): states equal in `accept` but not in `adist` or the EDGE ACCEPT share a refining set and merge where transitions allow.
#
# Minimizer-only by construction (r155 ACCEPT-1: its red equals a compare-
# only plant's; the intern half is S3784's, compare AND hash). Witness:
# tests/core/product_check.c (core): the adist witnesses (`a+?(?=a?b)`).
# Drilled on a scratch copy of the lane's tree (lane gfu2bfix2,
# 2026-12-03); read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3800
SAB_ID="S3800-minimize-runs-accept-only"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="core"
SAB_DESC='the minimizer'\''s initial partition ends a run of sorted keys only where accept changes: states equal in accept but not in adist or the edge accept share a refining set and merge, so a product machine answers a different match end or start'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3800."
SAB_REACH_POP="tests/core/product_check.c|a\+\?\(\?=a\?b\)|1"
SAB_COUNT=1
SAB_BEFORE='            while (hi < k && pcrec_dview_accept_cmp(key[hi].v, key[lo].v) == 0)'
SAB_AFTER='            while (hi < k && key[hi].v->accept == key[lo].v->accept) /* SABOTAGE S3800 */'
