# S4081 -- K176's cost fix (lane u2e2b2abi2, 2026-12-04): RECOVER names no seeder, so its dead-entry test is asked of the reverse machine alone and lands on default lookahead artifacts whose forward accept never reaches a dead cell (+1 instruction per reverse byte, u2e2b2abi's cost spot)
#
# Witness: tests/lookaround/run_product_emit.sh's DEADCOST rows: default
# `a*(?=b)`, `\w+(?=\W)`, `x*(?!a)`, `\b(?<![aeiou])\w+(?=[aeiou])` carry the
# line under the plant. Answer-free (the line is never taken there), so only
# the text check can see it.
# REACH: the unplanted default artifact is a seeded RECOVER walk on the DFA
# without the line.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4081
SAB_ID="S4081-recover-seeder-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='unanch_scan passes no seeder to RECOVER'"'"'s reverse block: the dead-entry test is emitted wherever the reverse machine has a dead cell, reachable or not'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4081."
SAB_REACH='"$TREE/build/pcrec-harness" -p rx --features all -o r.c --pattern "a*(?=b)" && grep -q "rx_reverse_seed_state\[" r.c && ! grep -q "if (rx_reverse_is_dead(reverse_state)) return 0;" r.c && echo "deadcost: seeded RECOVER walk, no dead-entry test"'
SAB_REACH_EXPECT='deadcost: seeded RECOVER walk, no dead-entry test'
SAB_COUNT=1
SAB_BEFORE='    emit_reverse_block(c, rev, dfa_dir_reverse.c.name, nostart, fwd->d);'
SAB_AFTER='    emit_reverse_block(c, rev, dfa_dir_reverse.c.name, nostart, NULL);   /* SABOTAGE S4081 */'
