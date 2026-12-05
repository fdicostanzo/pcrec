#!/usr/bin/env bash
# S4091 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): r171 CHECKS-4: the reverse priming window is one byte short (the priming walk starts a byte nearer the decoded end)
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `(?=ab)|a` on "abab" from 0 answers no match where PCRE2 answers (0,0).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4091
SAB_ID='S4091-reverse-prime-window-short'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='r171 CHECKS-4: the reverse priming window is one byte short (the priming walk starts a byte nearer the decoded end)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4091.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?=ab)|a" && grep -q "for (size_t reverse_prime_position = subject_length - match_end_position > 2 ? match_end_position + 2" r.c && echo REACH-RWINDOW'
SAB_REACH_EXPECT='REACH-RWINDOW'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                        e, b, e, b);'
SAB_AFTER='                        e, b - 1, e, b - 1);   /* SABOTAGE S4091 */'
