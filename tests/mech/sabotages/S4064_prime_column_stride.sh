# S4064 -- [CHECKERS] U2e-2 (a) PRIME (lane u2e2b2fix, 2026-12-04, review r171 CHECKS-1): the primed start-index column is read at the PRIMING table's class count instead of the machine's (row stride)
#
# Witness: tests/lookaround/product_prime.rxt's `(?<=aaaa)x` block (five
# priming rows over two priming classes, a column of three machine classes)
# under run_product_emit.sh's levers: `aaaax` from 0 -> libpcre2 `4 5`; the
# plant reads the column at `row * 2`. Every earlier block's column is
# constant along a row, so it is green on the plant.
# REACH: the artifact reads the column at `forward_prime_row * 3`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4064
SAB_ID="S4064-prime-column-stride"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='seed_emit_primed strides the start-index column by the priming classes, not the machine classes ((a), gate item 7)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4064."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "(?<=aaaa)x" && grep -ho "forward_primed_seed_state\[forward_prime_row \* 3 " r.c'
SAB_REACH_EXPECT='forward_primed_seed_state[forward_prime_row * 3 '
SAB_COUNT=1
SAB_BEFORE='                   dfa_fragf(f->cx, "%s * %d + ", row, f->d->ncls));'
SAB_AFTER='                   dfa_fragf(f->cx, "%s * %d + ", row, pt->ncls)); /* SABOTAGE S4064 */'
