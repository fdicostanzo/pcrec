# S4080 -- K176's cost fix (lane u2e2b2abi2, 2026-12-04): the seeded dead-entry fact asks only row 0 of a primed reverse column, so a dead cell in a later row reads as unreachable and RECOVER loses its test
#
# Witness (r172 CHECKS-2, lane u2e2b3cfix): answer-SAME and sanitizer-clean
# since (c); a text pin on the seeded fact's never-narrower bound: the plant
# asks only row 0 of `x*(?!ab)`'s primed reverse column (live in rows 0 and 1,
# dead in row 2), so the artifact loses RECOVER's dead-entry statement, which
# run_product_emit.sh's DEADSTART cells require it to carry.
# REACH: the unplanted artifact carries RECOVER's dead-entry statement.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4080
SAB_ID="S4080-seeded-entry-row-zero-only"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='dfa_seeded_entry_can_be_dead reads only row 0 of a primed column: a later row'"'"'s dead cell is missed and the artifact loses the dead-entry statement the never-narrower bound pins (text pin; unreachable since (c))'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4080."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "x*(?!ab)" && grep -h "if (rx_reverse_is_dead(reverse_state)) return 0;" r.c'
SAB_REACH_EXPECT='        if (rx_reverse_is_dead(reverse_state)) return 0;'
SAB_COUNT=1
SAB_BEFORE='    const int rows = pcrec_dfa_seed_rows(rd);'
SAB_AFTER='    const int rows = 1;   /* SABOTAGE S4080 */'
# u2e2b3c (U2e-2 (c), 2026-12-04): the dead entry is unreachable since (c); run_product_emit.sh's DEADSTART now catches this as the carried-test check (the artifact must carry K176's test)
