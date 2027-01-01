#!/usr/bin/env bash
# S6032 -- R-70: the landmark walk's LMHIT site no longer states the hit stream: the walk's byte loop is the plain
# `while`, two taken jumps a byte under gcc again.
# (Lane r70, 2026-12-31; kit ruling R-2: a row that drops the rotation at LMHIT.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk): every `walk` witness's forced artifact
# (`--memfn=walk-rotated`, R-71: OFF by default) lacks the rotated loop.
SAB_ID="S6032-lmhit-stream-unstated"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="landwalk"
SAB_DESC='the landmark walk states no hit stream: its byte loop is not rotated under the lever'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6032."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "\\p{Lowercase}+\\p{Uppercase}" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "!rx_landmark_bytes\[subject\[landmark_position\]\]" "$REACH_TMP/o.c" && echo REACH-S6032'
SAB_REACH_EXPECT='REACH-S6032'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                        .kind = MF_SK_DFA_SCAN, .stream = true };'
SAB_AFTER='                        .kind = MF_SK_DFA_SCAN, .stream = false };   /* SABOTAGE S6032 */'
