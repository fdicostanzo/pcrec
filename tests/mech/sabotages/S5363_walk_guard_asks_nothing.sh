#!/usr/bin/env bash
# S5363 (K249, review r344, lane needbyte2) -- THE REACH GUARD GOES TO THE FORWARD SCAN WITHOUT THE TEST, so a text
# without the needed byte is read again to its end.
# No answer moves: tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5363-walk_guard_asks_nothing'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the test ahead of the reach guard is not emitted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5363.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?<=x)q[^;]*;" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5363'
SAB_REACH_EXPECT='REACH-S5363'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pcrec_sb_puts(c, "        if (landmark_position < lmwalk_reach) {\n");
        emit_presence_only(cx, c, "            ");'
SAB_AFTER='        pcrec_sb_puts(c, "        if (landmark_position < lmwalk_reach) {\n");   /* SABOTAGE S5363 */'
