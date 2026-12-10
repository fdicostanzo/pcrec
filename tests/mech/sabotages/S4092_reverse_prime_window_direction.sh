#!/usr/bin/env bash
# S4092 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): r171 CHECKS-4: the reverse priming window is walked in the forward direction (left to right from the decoded end)
# Detector (since 3d-A): tests/lookaround/product_walk.rxt under run_product_emit.sh's levers (8 cases red, lane u3ba). The first witness `(?=ab)|a` (product_value.rxt) is GREEN on the plant since SYNC-PRIME: its window walks one byte before the synchronizing `b`, and one byte reads alike in both directions (r201 A-4's lesson); REACH names the RED witness `a+(?=baz)` (r205 R-2: a REACH moves with the red witness, not the row's historical one).
# Re-anchored (lane u3ba, U3 step 3d-A; design S-NEW-5 IS this row): the walked part of the one reverse walk `rx_prime_rev` (from the first synchronizing byte, or the window's end, down to the decoded end) stepped left to right. Second witness: tests/lookaround/product_walk.rxt's `a+(?=baz)` on "aabaz" (libpcre2 `0 2`; the window `baz` walks `a`, `b`, two different non-synchronizing classes, before the synchronizing `z`).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4092
SAB_ID='S4092-reverse-prime-window-direction'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='r171 CHECKS-4: the reverse priming window is walked in the forward direction (left to right from the decoded end)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4092.'
SAB_REACH='PCREC_DFA_BUILD_TRACE=1 "$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "a+(?=baz)" 2>&1 | grep "site=priming-reverse" | grep -o "prime=sync"; grep -q "size_t high = subject_length - at > 3 ? at + 3 : subject_length" r.c && grep -q "rx_prime_rev(subject, subject_length, match_end_position)" r.c && echo REACH-RWINDOW'
SAB_REACH_EXPECT='prime=sync
REACH-RWINDOW'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pcrec_sb_printf(c, "    while (position > at)\n"
                        "        row = %s[row * %d + %s[subject[--position]]];\n",'
SAB_AFTER='        pcrec_sb_printf(c, "    for (size_t from = at; from < position; from++)   /* SABOTAGE S4092 */\n"
                        "        row = %s[row * %d + %s[subject[from]]];\n",'
