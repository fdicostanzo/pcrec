#!/usr/bin/env bash
# S5307 (K249, lane needbyte) -- THE CHARACTER WALK COUNTS AS PROVING PRESENCE. No answer moves:
# tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5307-char_walk_counts_as_presence'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the character-stepped walk, which looks for no byte, asks for no pre-check'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5307.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern "(*UCP)\\bx" && grep -q "define RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5307'
SAB_REACH_EXPECT='REACH-S5307'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { .c = { "char-step", 0, locate_island_applies }, SAYS_LOCATE(CLP_OWN, NULL),'
SAB_AFTER='    { .c = { "char-step", 0, locate_island_applies }, SAYS_LOCATE(CLP_SELF, NULL),   /* SABOTAGE S5307 */'
