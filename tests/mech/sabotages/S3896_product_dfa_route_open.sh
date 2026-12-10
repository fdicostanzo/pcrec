# S3896 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the `product-unemitted` decline row answers both engines: a lever compile selects the DFA, whose emitter for a product machine is not built (RE-AIMED at U2e-2 (f), lane u2e2b6: see SAB_DESC)
#
# Witness: tests/core/ (run_core_tests.sh's island-exclusion rows under the lever: `(?<=ab)\bc` -e utf8 --ucp must
# be REFUSED naming the exclusion; the plant compiles it to RX_DFA_SCAN "char-step").
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3896
SAB_ID="S3896-product-dfa-route-open"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="core"
SAB_DESC='the island exclusion of a product lookaround answers the DFA: the char-stepped island (lookarounds erased) hosts the product (re-aimed at (f) from the deleted `product-unemitted` row)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3896."
SAB_REACH_POP='tests/core/run_core_tests.sh|a lookaround beside a word boundary over the Unicode|1'
SAB_COUNT=1
SAB_BEFORE='    { ISLAND_PRODUCT_WHY, ix_product,      0u },'
SAB_AFTER='    { ISLAND_PRODUCT_WHY, ix_product,      ENGM_DFA },   /* SABOTAGE S3896 */'
# RE-AIMED by u2e2b6 (U2e-2 (f), checkers.md (f): "re-aimed, not retired, to (e2)'s exclusion", same class: a
# product route opened where no emitter exists). Its old SAB_BEFORE (`return ENGM_VM;   /* the DFA route,
# declined until U2e-2 */`, the deleted `product-unemitted` row) is gone with the row. Distinct from S4006 (which
# DELETES the exclusion row): here the row stays and answers the DFA, so the island's char-stepped machine (its
# lookaround ERASED) hosts the product: `(?<=ab)\bc` -e utf8 --ucp compiles to `char-step` (E-13: `ab c` ->
# match 3 4, libpcre2 nomatch) instead of the island's refusal by name.
