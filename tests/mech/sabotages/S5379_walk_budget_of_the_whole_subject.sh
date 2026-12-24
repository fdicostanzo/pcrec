#!/usr/bin/env bash
# S5379 (K249, review r348 F4, lane needbyte3) -- THE WALK'S BUDGET IS A 32ND OF THE WHOLE SUBJECT, not of the
# text from `search_from` on, so a search that starts late walks all of its text before it asks.
# No answer moves: tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5379-walk_budget_of_the_whole_subject'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the walked bytes that pay for the test are counted against the whole subject'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5379.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]+@x" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5379'
SAB_REACH_EXPECT='REACH-S5379'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='size_t lmwalk_pays = (subject_length - search_from) / 32;'
SAB_AFTER='size_t lmwalk_pays = subject_length / 32;'
