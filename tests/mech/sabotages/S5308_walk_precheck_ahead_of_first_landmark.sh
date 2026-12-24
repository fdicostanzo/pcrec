#!/usr/bin/env bash
# S5308 (K249, lane needbyte) -- THE WALK RUNS ITS PRE-CHECK ON EVERY CALL, ahead of the first
# landmark, so a text of dense matches pays for it (1.19 times, measured). No answer moves:
# tests/codegen/run_landmark_walk.sh (arm landwalk) reads the emitted test.
SAB_ID='S5308-walk_precheck_ahead_of_first_landmark'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='landwalk'
SAB_DESC='the pre-check inside the walk no longer waits for a first landmark that gave no match'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5308.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]+@x" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5308'
SAB_REACH_EXPECT='REACH-S5308'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (landmark_position != search_from && !lmwalk_tested) {'
SAB_AFTER='if (!lmwalk_tested) {'
