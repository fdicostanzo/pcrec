#!/usr/bin/env bash
# S5364 (K249, review r344, lane needbyte2) -- A WALK BACK THAT FINDS NO START COSTS NOTHING in the count, so landmarks
# that fail there never pay for the test.
# No answer moves: tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5364-walk_back_not_counted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the bytes of a failed walk back are not counted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5364.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]+@x" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5364'
SAB_REACH_EXPECT='REACH-S5364'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='"lmwalk_read += match_end_position - rewind_position; "'
SAB_AFTER='""   /* SABOTAGE S5364 */'
