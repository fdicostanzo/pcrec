# S4030 -- [CHECKERS] U2e-2 (a) PRIME (lane u2e2b2, 2026-12-04): AXIS D's `primed` row never applies, so a primed machine takes `seeded` (the one-byte seed, E-1's wrong answers)
#
# Witness: tests/lookaround/product_prime.rxt under run_product_emit.sh's
# levers: `(?<=ab)c` on "abc" -> libpcre2 `2 3` (the plant answers nomatch),
# and every block's artifact loses its `primed_seed_state` table.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4030
SAB_ID="S4030-prime-never-applies"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='seed_primed_applies answers false: the primed column is never read ((a), gate item 7)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4030."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "(?<=ab)c" && grep -h "RX_ENGINE \"dfa\"\|primed_seed_state\[" r.c'
SAB_REACH_EXPECT='RX_ENGINE "dfa"
primed_seed_state['
SAB_COUNT=1
SAB_BEFORE='{ const UnanchStart *u = s->us; return !u->formw && pcrec_dfa_seed_rows(s->d) > 1; }'
SAB_AFTER='{ (void)s; return false; /* SABOTAGE S4030 */ }'
