# S4063 -- K176 (lane u2e2b2fix, 2026-12-04, review r171 ANSWERS-1): RECOVER's reverse walk (the seeded arm only) loses its dead-entry test: the artifact no longer carries the statement the never-narrower bound requires (a text pin; the dead entry is unreachable since (c), r172b CHECKS-2)
# SCOPE (r171c NOTE-2, lane u2e2b3): the plant edits ONLY `emit_scan_loop`'s `seeder` arm, the one
# RECOVER takes; rev-end's and the landmark walk's reverse forms pass no seeder and KEEP the test.
#
# Witness (r172 CHECKS-2, lane u2e2b3cfix): this plant is answer-SAME and
# sanitizer-clean since (c) (the dead entry is unreachable there); it guards
# the NEVER-NARROWER bound of the seeded fact (`dfa_seeded_entry_can_be_dead`
# keeps the test wherever BASE's lever carriers had it), as a TEXT pin:
# run_product_emit.sh's DEADSTART cells (`x*(?!ab)` on "xab" from 0, `x*(?=ab)`
# on "ab") require the artifact to carry RECOVER's dead-entry statement.
# REACH: the unplanted artifact carries RECOVER's dead-entry statement.
# RE-ANCHORED (lane u2e2b2abi2): RECOVER's walk now asks the seeded fact
# (`dfa_seeded_entry_can_be_dead`, its forward machine as the seeder); the
# plant skips the test on that arm, the one RECOVER takes.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4063
SAB_ID="S4063-reverse-dead-entry-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='emit_scan_loop skips the dead-entry test on its seeded arm (RECOVER; rev-end and landmark keep it): the artifact loses the dead-entry statement the never-narrower bound pins (text pin; unreachable since (c))'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4063."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "x*(?!ab)" && grep -h "if (rx_reverse_is_dead(reverse_state)) return 0;" r.c'
SAB_REACH_EXPECT='        if (rx_reverse_is_dead(reverse_state)) return 0;'
SAB_COUNT=1
SAB_BEFORE='        : f->seeder ? dfa_seeded_entry_can_be_dead(f->cx, f->seeder, f->d)'
SAB_AFTER='        : f->seeder ? !f->dir->reverse && dfa_seeded_entry_can_be_dead(f->cx, f->seeder, f->d) /* SABOTAGE S4063 */'
# u2e2b3c (U2e-2 (c), 2026-12-04): the dead entry is unreachable since (c); run_product_emit.sh's DEADSTART now catches this as the carried-test check (the artifact must carry K176's test)
