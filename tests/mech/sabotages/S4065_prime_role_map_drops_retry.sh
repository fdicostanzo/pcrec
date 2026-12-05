# S4065 -- [CHECKERS] U2e-2 (a) PRIME (lane u2e2b2fix, 2026-12-04, review r171 CHECKS-2): the priming role map loses the retry machine (`Job.nedfa`), the sibling of S4032's reverse arm
#
# Witness: run_product_emit.sh's ROLES row `(?<=ab)c?` under the levers: the
# find-all retry machine carries a primed column, and prime_pool_emit's role
# check refuses the compile (an internal error naming the unmapped machine).
# No `.rxt` answer reaches the retry column at (a) (its answers are (b)'s).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4065
SAB_ID="S4065-prime-role-map-drops-retry"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='dfa_prime_of maps no priming table to Job.nedfa: the per-role REACH row is the net ((a), gate item 7)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4065."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "(?<=ab)c?" && grep -ho "rx_retry_primed_seed_state\[" r.c | sort -u'
SAB_REACH_EXPECT='rx_retry_primed_seed_state['
SAB_COUNT=1
SAB_BEFORE='    const Nfa *nfa = d == &job->dfa || d == &job->adfa || d == &job->nedfa ? &job->nfa'
SAB_AFTER='    const Nfa *nfa = d == &job->dfa || d == &job->adfa ? &job->nfa   /* SABOTAGE S4065 */'
