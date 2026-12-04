# S4031 -- [CHECKERS] U2e-2 (a) PRIME (lane u2e2b2, 2026-12-04): the forward priming window one byte short (`before - 1` bytes walked)
#
# Witness: tests/lookaround/product_prime.rxt under run_product_emit.sh's
# levers: `(?<=ab)c` on "abc" -> libpcre2 `2 3` (the plant walks only the
# `b`, reads the column at the wrong row and answers nomatch). REACH: the
# artifact walks a two-byte window (`handoff_position > 2`).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4031
SAB_ID="S4031-prime-window-short"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prodemit"
SAB_DESC='the forward priming window walks before - 1 bytes ((a), gate item 7)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4031."
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features lookaround -o r.c --pattern "(?<=ab)c" && grep -h "RX_ENGINE \"dfa\"\|prime_position = handoff_position > 2" r.c'
SAB_REACH_EXPECT='RX_ENGINE "dfa"
prime_position = handoff_position > 2'
SAB_COUNT=1
SAB_BEFORE='            : dfa_fragf(f->cx, "%s > %d ? %s - %d : 0", f->from, b, f->from, b);'
SAB_AFTER='            : dfa_fragf(f->cx, "%s > %d ? %s - %d : 0", f->from, b - 1, f->from, b - 1); /* SABOTAGE S4031 */'
