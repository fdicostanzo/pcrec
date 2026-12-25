#!/usr/bin/env bash
# S5393 (D232, lane needbyte4) -- THE CHARACTER WALK THROWS THE FOUND WORD AWAY. No answer moves:
# tests/litscan/needed_level.py (arm memfnreach) is the detector, by the blocks walked ahead of the word.
SAB_ID='S5393-char_walk_ignores_the_handoff'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the character walk runs the pre-check and starts at the caller position all the same'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5393.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8  -o "$REACH_TMP/o.c" --pattern "(*UCP)\\bfoo\\b" && grep -q "define RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o.c" && ! grep -q "define RX_REQ_HANDOFF \"none\"" "$REACH_TMP/o.c" && echo REACH-S5393'
SAB_REACH_EXPECT='REACH-S5393'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    isl_forward(cx, c, &tf, f, from);'
SAB_AFTER='    isl_forward(cx, c, &tf, f, "search_from");   /* SABOTAGE S5393 */'
