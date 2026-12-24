#!/usr/bin/env bash
# S5380 (K249, review r348 F3, lane needbyte3) -- THE REACH GUARD ASKS AGAIN WHAT THE COUNT HAS ANSWERED, so
# one call reads the text three times.
# No answer moves: tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5380-walk_guard_asks_again'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the test ahead of the forward scan runs even where the call has asked it already'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5380.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "e[a-z]*@[a-z@]*;" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5380'
SAB_REACH_EXPECT='REACH-S5380'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                   "            if (lmwalk_pays != (size_t)-1) {\n");'
SAB_AFTER='                   "            if (lmwalk_pays != 0) {\n");   /* SABOTAGE S5380 */'
