#!/usr/bin/env bash
# S5304 (K249, lane needbyte) -- THE LANDMARK WALK COUNTS AS PROVING PRESENCE. No answer moves:
# tests/litscan/needed_level.py (arm memfnreach; basic blocks a byte) is the detector.
SAB_ID='S5304-walk_counts_as_presence'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the landmark walk asks for no pre-check, so a text without the needed byte is walked at every landmark'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5304.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]+@x" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5304'
SAB_REACH_EXPECT='REACH-S5304'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.presence = CLP_OWN, .proves = lmwalk_proves,'
SAB_AFTER='.presence = CLP_SELF, .proves = lmwalk_proves, /* SABOTAGE S5304 */'
