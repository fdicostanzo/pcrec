# S4063 -- K176 (lane u2e2b2fix, 2026-12-04, review r171 ANSWERS-1): RECOVER's reverse walk loses its dead-entry test, so a dead reverse start steps from the dead sentinel
#
# Witness: tests/lookaround/run_product_emit.sh's DEADSTART cells under the
# levers: `x*(?!ab)` on "xab" from 0 (a primed reverse column whose refuting
# row is dead) and `x*(?=ab)` on "ab" (the `e == n` arm, dead `s0`) SEGV or
# report under ASan+UBSan, and the marked copy never takes the dead entry.
# REACH: the unplanted artifact carries RECOVER's dead-entry statement.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4063
SAB_ID="S4063-reverse-dead-entry-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='emit_scan_loop skips the dead-entry test on the reverse direction: the K176 out-of-bounds step from the dead sentinel'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4063."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "x*(?!ab)" && grep -h "if (rx_reverse_is_dead(reverse_state)) return 0;" r.c'
SAB_REACH_EXPECT='        if (rx_reverse_is_dead(reverse_state)) return 0;'
SAB_COUNT=1
SAB_BEFORE='    if (f->entry_set ? f->entry_dead : dfa_entry_can_be_dead(f->d)) {'
SAB_AFTER='    if (f->entry_set ? f->entry_dead : !f->dir->reverse && dfa_entry_can_be_dead(f->d)) { /* SABOTAGE S4063 */'
