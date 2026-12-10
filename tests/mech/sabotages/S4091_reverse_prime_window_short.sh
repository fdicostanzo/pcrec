#!/usr/bin/env bash
# S4091 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): r171 CHECKS-4: the reverse priming window is one byte short (the priming walk starts a byte nearer the decoded end)
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `(?=ab)|a` on "abab" from 0 answers no match where PCRE2 answers (0,0).
# Re-anchored (lane u3ba, U3 step 3d-A): the bound is the one reverse walk's `high` in `rx_prime_rev`; REACH asserts its `prime=` shape and the call at the decoded end.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4091
SAB_ID='S4091-reverse-prime-window-short'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='r171 CHECKS-4: the reverse priming window is one byte short (the priming walk starts a byte nearer the decoded end)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4091.'
SAB_REACH='PCREC_DFA_BUILD_TRACE=1 "$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?=ab)|a" 2>&1 | grep "site=priming-reverse" | grep -o "prime=sync"; grep -q "size_t high = subject_length - at > 2 ? at + 2 : subject_length" r.c && grep -q "rx_prime_rev(subject, subject_length, match_end_position)" r.c && echo REACH-RWINDOW'
SAB_REACH_EXPECT='prime=sync
REACH-RWINDOW'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        : dfa_fragf(cx, "subject_length - at > %d ? at + %d : subject_length", b, b);'
SAB_AFTER='        : dfa_fragf(cx, "subject_length - at > %d ? at + %d : subject_length", b - 1, b - 1);   /* SABOTAGE S4091 */'
