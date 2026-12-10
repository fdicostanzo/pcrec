#!/usr/bin/env bash
# S4466 -- [CHECKERS] U3 step 3d-A THE ONE WALK (lane u3ba, 2026-12-09; design S-NEW-4): the forward window's low bound is `at - before` UNCLAMPED (a size_t wrap: no scan, no walk, row 0 at a start with fewer than `before` bytes before it)
# Detector: tests/lookaround/product_walk.rxt under run_product_emit.sh's levers: `(?<=ab|xyz)c` on "abc" -> libpcre2 `2 3` (before 3, two bytes before the start, their row not row 0: the plant answers nomatch).
# REACH: the witness's forward priming table is `prime=sync`, its window 3 bytes, and its artifact calls the one walk at the handoff.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4466
SAB_ID='S4466-prime-window-unclamped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the forward priming window bound at - before is not clamped at 0 (3d-A, S-NEW-4)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4466.'
SAB_REACH='PCREC_DFA_BUILD_TRACE=1 "$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features lookaround -o r.c --pattern "(?<=ab|xyz)c" 2>&1 | grep "site=priming-forward" | grep -o "prime=sync"; grep -o "size_t low = at > 3 ? at - 3 : 0" r.c'
SAB_REACH_EXPECT='prime=sync
size_t low = at > 3 ? at - 3 : 0'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        : dfa_fragf(cx, "at > %d ? at - %d : 0", b, b);'
SAB_AFTER='        : dfa_fragf(cx, "at - %d + 0 * %d", b, b);   /* SABOTAGE S4466 */'
