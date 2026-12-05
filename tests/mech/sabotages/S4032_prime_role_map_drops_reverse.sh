# S4032 -- [CHECKERS] U2e-2 (a) PRIME (lane u2e2b2, 2026-12-04): the priming role map loses the reverse machine (`Job.rdfa` -> `Job.rnfa`), so a primed reverse column has no table
#
# Witness: tests/lookaround/product_prime.rxt's `x*(?=ab)[ab]+` (a primed
# REVERSE column, E-15) under run_product_emit.sh's levers: prime_pool_emit's
# role check refuses the compile (an internal error naming the unmapped
# machine) rather than emit a start it cannot prime.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4032
SAB_ID="S4032-prime-role-map-drops-reverse"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='dfa_prime_of maps no machine to Job.rnfa: the emit-entry role check is the net ((a), gate item 7)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4032."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "x*(?=ab)[ab]+" && grep -h "reverse_primed_seed_state\[" r.c'
SAB_REACH_EXPECT='reverse_primed_seed_state['
SAB_COUNT=1
SAB_BEFORE='                   : d == &job->rdfa ? &job->rnfa : NULL;'
SAB_AFTER='                   : NULL;   /* SABOTAGE S4032 */'
