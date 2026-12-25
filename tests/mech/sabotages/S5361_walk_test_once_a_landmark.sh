#!/usr/bin/env bash
# S5361 (K249, review r344, lane needbyte2) -- THE WALK ASKS ITS TEST AT EVERY LANDMARK once it has paid for one: a
# text whose needed byte stands at its end is read once for each landmark.
# No answer moves: tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5361-walk_test_once_a_landmark'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the walk no longer remembers that it asked for the needed byte'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5361.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?<=x)q[^;]*;" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5361'
SAB_REACH_EXPECT='REACH-S5361'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='"            lmwalk_pays = (size_t)-1;   // once a call\n"'
SAB_AFTER='""   /* SABOTAGE S5361 */'
