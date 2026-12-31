#!/usr/bin/env bash
# S6033 -- R-70: pf_walk's rotated text does not read its deny: --memfn=no-walk-rotated no longer restores the plain
# `while` loop at the landmark walk.
# (Lane r70, 2026-12-31.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk): every `walk` witness's deny still holds the rotated loop.
SAB_ID="S6033-walk-rotated-deny-unread"
SAB_FILE="memfn/src/pffind.c"
SAB_SUITES="landwalk"
SAB_DESC='the rotated walk ignores --memfn=no-walk-rotated'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6033."
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-walk-rotated -o "$REACH_TMP/o.c" --pattern "\\p{Lowercase}+\\p{Uppercase}" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "!rx_landmark_bytes\[subject\[landmark_position\]\]" "$REACH_TMP/o.c" && echo REACH-S6033'
SAB_REACH_EXPECT='REACH-S6033'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        !kit_opt_denied(r->site.opts, "walk-rotated"))'
SAB_AFTER='        1)   /* SABOTAGE S6033 */'
