#!/usr/bin/env bash
# S6076 -- R-70 / review r444 CODE-1 (its smaller sibling): the window family's legacy translation (window_legacy.c)
# drops the field-by-field copy of hit_stream, so the translated site pf_walk reads states no hit stream and the
# LMHIT walk's byte loop is the plain `while` again under the lever (review r444's plant V2; R-71: the lever
# `--memfn=walk-rotated`, re-aimed by lane r71) and in the default (R-72: ON by default, the walk macro lost;
# review r454 F6).
# (Lane r70fix, 2026-12-31; id from main, R-11.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk): every `walk` witness's forced artifact lacks the
# rotated loop, and its default artifact the walk macro's #if block and use.
SAB_ID="S6076-hit-stream-not-translated"
SAB_FILE="memfn/src/window_legacy.c"
SAB_SUITES="landwalk"
SAB_DESC='the window legacy translation drops hit_stream: the landmark walk is not rotated under the lever'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6076."
SAB_REACH='"$PCREC" --features all -p rx --no-captures --memfn=walk-rotated -o "$REACH_TMP/o.c" --pattern "[a-z]+[A-Z]" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "!rx_landmark_bytes\[subject\[landmark_position\]\], 1)) do landmark_position++; while" "$REACH_TMP/o.c" && echo REACH-S6076'
SAB_REACH_EXPECT='REACH-S6076'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    t->hit_stream = s->hit_stream;'
SAB_AFTER='    t->hit_stream = 0;   /* SABOTAGE S6076 */'
