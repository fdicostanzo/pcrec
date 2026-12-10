# S4006 -- [CHECKERS] U2e-2 R10 (lane u2e2b1, 2026-12-04): the island's `product` exclusion row removed (a product lookaround reaches the char-stepped island, whose machines erase it)
#
# Witness: tests/core/ (run_core_tests.sh's island-exclusion rows under both
# levers: `(?<=ab)\bc` -e utf8 --ucp compiles to RX_DFA_SCAN "char-step";
# after (f) S3896 is its sibling: the row kept, answering the DFA).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4006
SAB_ID="S4006-island-product-exclusion-removed"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="core"
SAB_DESC='island_excls[] loses its product row ((e2), r168 A1)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4006."
SAB_REACH_POP='tests/core/run_core_tests.sh|a lookaround beside a word boundary over the Unicode|1'
SAB_COUNT=1
SAB_BEFORE='    { ISLAND_PRODUCT_WHY, ix_product,      0u },'
SAB_AFTER='    /* SABOTAGE S4006: the product exclusion removed */'
# re-anchored by u2e2b1fix (r170 MEMSTRUCT-3, 2026-12-04): island_excls[] gained its `mask` column
