#!/usr/bin/env bash
# S4090 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): the `^` walker writes an end that the next byte decides at the position of that byte, ignoring its distance
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `^(?:abcd\b|ab(?=cd))` on "abcde" answers (0,4) where PCRE2 answers (0,2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4090
SAB_ID='S4090-attempt-wide-read-undecoded'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the `^` walker writes an end that the next byte decides at the position of that byte, ignoring its distance'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4090.'
SAB_REACH='"$TREE/build/pcrec-harness" --engine=dfa -p rx --features all -o r.c --pattern "^(?:abcd\\b|ab(?=cd))" && grep -q "last = at - 3;" r.c && echo REACH-ATTEMPT'
SAB_REACH_EXPECT='REACH-ATTEMPT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const int due = split ? walk_end(w, s, upc_of_class(d, c), 1) : 0;'
SAB_AFTER='        const int due = split && walk_end(w, s, upc_of_class(d, c), 1) ? 2 : 0;   /* SABOTAGE S4090 */'
