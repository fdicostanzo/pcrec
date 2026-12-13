# S3994 -- [CHECKERS] U2e-2 R3 (lane u2e2b1, 2026-12-04): a lever row with no reader
#
# Witness: tests/core/ (harness_levers_check.py, run by run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3994
SAB_ID="S3994-lever-product-dead"
SAB_SUITES="core"
SAB_DESC='the one reader of a BIT lever removed, its row left (the dead-lever arm, r168b F2): `no-min-width` since U3 step 4a (was `product`)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3994."
SAB_REACH_POP='tests/core/run_core_tests.sh|harness_levers_check[.]py|1'
SAB_COUNT=1
SAB_FILE="src/gen/emit_dfa.c"
SAB_BEFORE='    if (pcrec_harness_lever_on(pcrec_harness_of(s->cx), LEVER_NO_MIN_WIDTH))'
SAB_AFTER='    if ((void)s, 0)   /* SABOTAGE S3994 (the dead-lever arm) */'
# re-aimed by u2e2b6 (U2e-2 (f), 2026-12-05): `product-emit` and its one reader deleted; the plant removes the
# `product` lever's ONE reader (t3_product_applies), so the dead-lever arm reads `product` with no reader
# re-aimed by u3flip (U3 step 4a, checkers.md r193 F15): `product` lost its one
# reader BY DESIGN (a no-op alias, exempted in harness_levers_check.py until 4c),
# so the arm's BIT plant moved to another bit lever's one reader, `no-min-width`
# (cand_min_width_applies): the plant keeps the row and removes the reader.
