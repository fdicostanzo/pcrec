#!/usr/bin/env bash
# S5365 (K249, review r344, lane needbyte2) -- A FAILED VERIFY COSTS NOTHING in the count, so landmarks that fail there
# never pay for the test.
# No answer moves: tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5365-verify_not_counted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the bytes of a failed verify are not counted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5365.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]+@x" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5365'
SAB_REACH_EXPECT='REACH-S5365'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='"            lmwalk_read += scan_position - lmwalk_start;\n"'
SAB_AFTER='""   /* SABOTAGE S5365 */'
