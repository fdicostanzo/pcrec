#!/usr/bin/env bash
# S5362 (K249, review r344, lane needbyte2) -- A LANDMARK OF SEVERAL BYTES COUNTS AS PROVING ITS LOWEST.
# No answer moves: tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5362-landmark_set_proves_its_lowest'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='lmwalk_proves names a byte of a landmark set, so another needed byte of that set reads as proven'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5362.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]+@x" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5362'
SAB_REACH_EXPECT='REACH-S5362'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return cand_proven_byte(pcrec_lmwalk(cx)->set);'
SAB_AFTER='    for (int b = 0; b < 256; b++) if (pcrec_lmwalk(cx)->set[b >> 3] >> (b & 7) & 1) return b;   /* SABOTAGE S5362 */
    return -1;'
