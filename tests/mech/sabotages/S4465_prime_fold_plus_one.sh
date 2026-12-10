#!/usr/bin/env bash
# S4465 -- [CHECKERS] U3 step 3d-A LENGTH FOLD (lane u3ba, 2026-12-09; design S-NEW-3b): the fold reads min(k, before) + 1
# Detector: tests/lookaround/product_walk.rxt under run_product_emit.sh's levers: `(?<=(?s).{3})x` on "abx" -> libpcre2 nomatch (the plant reads row 3 at the handoff, two bytes read: `2 3`).
# REACH: the witness's forward priming table is `prime=fold` and its artifact calls the one walk at the handoff.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4465
SAB_ID='S4465-prime-fold-plus-one'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the LENGTH FOLD reads min(k, before) + 1 (3d-A, S-NEW-3b)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4465.'
SAB_REACH='PCREC_DFA_BUILD_TRACE=1 "$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features lookaround,modifiers -o r.c --pattern "(?<=(?s).{3})x" 2>&1 | grep "site=priming-forward" | grep -o "prime=fold"; grep -o "rx_prime_fwd(subject, subject_length, handoff_position)" r.c'
SAB_REACH_EXPECT='prime=fold
rx_prime_fwd(subject, subject_length, handoff_position)'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                        dfa_fragf(cx, "%s > %d ? %d : (unsigned)(%s)", k, b, b, k));'
SAB_AFTER='                        dfa_fragf(cx, "(%s > %d ? %d : (unsigned)(%s)) + 1u", k, b, b, k));   /* SABOTAGE S4465 */'
