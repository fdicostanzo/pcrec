#!/usr/bin/env bash
# S6073 -- R-70 / review r444 CODE-2: S68's DD-12 (7) defect on the ROTATED arm of the table walk: the hit-stream
# site's `if (__builtin_expect(C, 1)) do lo++; while (C);` (the lever `--memfn=walk-rotated`; R-72: ON by default, the
# gcc arm of the walk macro `<UP>_MF<h>_PFWALK`, written by the same line) advances through `<prefix>_next_pos` instead
# of `++`. It changes no answer under the byte backend (next_pos IS lo + 1); S68 plants the plain arm, which the
# hit-stream site takes denied and in the default macro's #else arm (review r454 F6: at R-71 no hit-stream site took it).
# (Lane r70fix, 2026-12-31; id from main, R-10. RE-ANCHORED by lane r71, 2026-12-31: the rotated text is exp1 and the
# fixture and the reach state the lever; intent re-verified, the same defect on the same arm.)
# Detector: tests/codegen/run_codegen_tests.sh [M5-SEAM/DD-12(7)] (arm codegen): the landmark-walk fixture
# `residlmwalk` declares next_pos:0 and its engine body now calls rx_next_pos once (its own guard holds that the
# fixture reaches the rotated walk).
SAB_ID="S6073-residual-in-rotated-walk"
SAB_FILE="memfn/src/pffind.c"
SAB_SUITES="codegen"
SAB_DESC='the rotated landmark walk advances via <prefix>_next_pos instead of lo++ (DD-12 (7) on the hit-stream arm)'
SAB_DOC_FIGURE="docs/dev/plan.md [DD-12] (7); S68 (the plain arm); tests/codegen/run_codegen_tests.sh's residlmwalk fixture"
SAB_REACH='"$PCREC" -p rx --no-captures --memfn=walk-rotated -o "$REACH_TMP/o.c" --pattern "[a-z]+[A-Z]" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "!rx_landmark_bytes\[subject\[landmark_position\]\], 1)) do landmark_position++; while" "$REACH_TMP/o.c" && echo REACH-S6073'
SAB_REACH_EXPECT='REACH-S6073'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        kit_out(o, "%sif (__builtin_expect(%s < %s && !%s[%s[%s]], 1)) do %s++; "
                "while (%s < %s && !%s[%s[%s]]);\n",
                ind, h->lo, h->n, t, h->s, h->lo, h->lo, h->lo, h->n, t, h->s, h->lo);'
SAB_AFTER='        /* SABOTAGE S6073: the rotated hot loop advances through the encoding residual instead of one byte. */
        kit_out(o, "%sif (__builtin_expect(%s < %s && !%s[%s[%s]], 1)) do %s = %s_next_pos(%s, %s, %s); "
                "while (%s < %s && !%s[%s[%s]]);\n",
                ind, h->lo, h->n, t, h->s, h->lo, h->lo, art->prefix, h->s, h->n, h->lo, h->lo, h->n, t, h->s, h->lo);'
