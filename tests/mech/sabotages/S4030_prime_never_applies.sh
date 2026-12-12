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
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features lookaround -o r.c --pattern "(?<=ab)c" && grep -h "RX_ENGINE \"dfa\"\|primed_seed_state\[" r.c'
SAB_REACH_EXPECT='RX_ENGINE "dfa"
primed_seed_state['
SAB_COUNT=1
SAB_BEFORE='{ const UnanchStart *u = s->us; return !u->formw && pcrec_dfa_seed_rows(s->d) > 1; }'
SAB_AFTER='{ (void)s; return false; /* SABOTAGE S4030 */ }'
# The second reader of the same fact: the forward restart reseed (`seed_cell_at`, U3
# 3d-B 7c46e2e10) keys on `pcrec_dfa_seed_rows(f->d) > 1` itself, not on the
# selected row, so with the row answering false it still named the never-emitted
# `<M>_primed_seed_state` table (a compile failure, ANOMALY, cloud mech 2026-12-11).
# Plant both readers so "primed never applies" is one consistent statement.
SAB_FILE2="src/gen/emit_dfa.c"
SAB_BEFORE2='    if (pcrec_dfa_seed_rows(f->d) > 1)
        return seed_cell_expr('
SAB_AFTER2='    if (false /* SABOTAGE S4030 */)
        return seed_cell_expr('
SAB_COUNT2=1
