#!/usr/bin/env bash
# S6033 -- R-71: pf_walk reads `walk-rotated` as R-70's deny row again (`!kit_opt_denied`) instead of the off-by-default
# PAIR it is (`kit_opt_state(..) > 0`): the rotated walk is the DEFAULT, where R-71 ships the text before R-70.
# (Lane r70, 2026-12-31, as "the deny unread"; RE-AIMED by lane r71, 2026-12-31: under the PAIR the deny alone is the
# default's text, so the defect worth a row is the default taking the lever's form; file renamed from
# S6033_walk_rotated_deny_unread.sh.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk): every `walk` witness's DEFAULT artifact holds the
# rotated loop, and the deny no longer equals the default.
SAB_ID="S6033-walk-rotated-default-on"
SAB_FILE="memfn/src/pffind.c"
SAB_SUITES="landwalk"
SAB_DESC='the rotated walk is the default again (walk-rotated read as a deny row)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6033."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "\\p{Lowercase}+\\p{Uppercase}" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "while (landmark_position < subject_length && !rx_landmark_bytes\[subject\[landmark_position\]\]) landmark_position++;" "$REACH_TMP/o.c" && echo REACH-S6033'
SAB_REACH_EXPECT='REACH-S6033'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        kit_opt_state(r->site.opts, "walk-rotated") > 0)'
SAB_AFTER='        !kit_opt_denied(r->site.opts, "walk-rotated"))   /* SABOTAGE S6033 */'
