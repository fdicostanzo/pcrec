# S4063 -- K176 (lane u2e2b2fix, 2026-12-04, review r171 ANSWERS-1): RECOVER's reverse walk (the seeded arm only) loses its dead-entry test, so a dead reverse start steps from the dead sentinel
# SCOPE (r171c NOTE-2, lane u2e2b3): the plant edits ONLY `emit_scan_loop`'s `seeder` arm, the one
# RECOVER takes; rev-end's and the landmark walk's reverse forms pass no seeder and KEEP the test.
#
# Witness: tests/lookaround/run_product_emit.sh's DEADSTART cells under the
# levers: `x*(?!ab)` on "xab" from 0 (a primed reverse column whose refuting
# row is dead) and `x*(?=ab)` on "ab" (the `e == n` arm, dead `s0`) SEGV or
# report under ASan+UBSan, and the marked copy never takes the dead entry.
# REACH: the unplanted artifact carries RECOVER's dead-entry statement.
# RE-ANCHORED (lane u2e2b2abi2): RECOVER's walk now asks the seeded fact
# (`dfa_seeded_entry_can_be_dead`, its forward machine as the seeder); the
# plant skips the test on that arm, the one RECOVER takes.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4063
SAB_ID="S4063-reverse-dead-entry-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='emit_scan_loop skips the dead-entry test on its seeded arm (RECOVER; rev-end and landmark keep it): the K176 out-of-bounds step from the dead sentinel'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4063."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "x*(?!ab)" && grep -h "if (rx_reverse_is_dead(reverse_state)) return 0;" r.c'
SAB_REACH_EXPECT='        if (rx_reverse_is_dead(reverse_state)) return 0;'
SAB_COUNT=1
SAB_BEFORE='        : f->seeder ? dfa_seeded_entry_can_be_dead(f->cx, f->seeder, f->d)'
SAB_AFTER='        : f->seeder ? !f->dir->reverse && dfa_seeded_entry_can_be_dead(f->cx, f->seeder, f->d) /* SABOTAGE S4063 */'
# u2e2b3c (U2e-2 (c), 2026-12-04): the dead entry is unreachable since (c); run_product_emit.sh's DEADSTART now catches this as the carried-test check (the artifact must carry K176's test)
