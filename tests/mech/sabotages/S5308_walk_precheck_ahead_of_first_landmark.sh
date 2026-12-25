#!/usr/bin/env bash
# S5308 (K249, lane needbyte) -- THE WALK RUNS ITS PRE-CHECK ON EVERY CALL, ahead of the first
# landmark, so a text with one landmark is searched twice from end to end. No answer moves:
# tests/litscan/needed_level.py (arm memfnreach) counts the bytes memchr is asked over.
SAB_ID='S5308-walk_precheck_ahead_of_first_landmark'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the pre-check inside the walk no longer waits until failed landmarks have paid for it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5308.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]+@x" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5308'
SAB_REACH_EXPECT='REACH-S5308'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (lmwalk_read > lmwalk_pays) {'
SAB_AFTER='if (lmwalk_pays != (size_t)-1) {'
