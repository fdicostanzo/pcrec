#!/usr/bin/env bash
# S5456 (D208 add. 10, lane backfloor) -- THE CHARACTER WALK ALONE HAS NO FLOOR (`emit_island`). No answer moves: the two
# `(*UCP)` `back` cells of tests/litscan/gate_growth.py (arm memfnreach) count the bytes.
SAB_ID='S5456-char_walk_floor_dropped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the character walk'\''s reverse pass goes back to the caller'\''s start; the byte scan keeps its floor'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5456.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern "(*UCP)\\bfoo[^#]*;" && grep -qF "if (pos <= handoff_position) break;" "$REACH_TMP/o.c" && echo REACH-S5456'
SAB_REACH_EXPECT='REACH-S5456'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const char *stop = rev_floor_of(cx, from);'
SAB_AFTER='    const char *stop = "search_from";   /* SABOTAGE S5456 */'
