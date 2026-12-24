#!/usr/bin/env bash
# S5394 (D232, lane needbyte4) -- THE MOVED WALK HAS NO FLOOR UNDER ITS SEED: \\bfoo\\b from inside the
# e-acute of C3 A9 66 6F 6F sees a letter before foo. Detector: tests/utf8/start_moves.py (arm startbnd).
SAB_ID='S5394-char_walk_seed_without_floor'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='startbnd'
SAB_DESC='under -fno-startpos-guard the seed of a character walk that starts at the found word reads a character that begins before the caller position'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5394.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -fno-startpos-guard -o "$REACH_TMP/o.c" --pattern "(*UCP)\\bfoo\\b" && grep -q "define RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o.c" && ! grep -q "define RX_REQ_HANDOFF \"none\"" "$REACH_TMP/o.c" && echo REACH-S5394'
SAB_REACH_EXPECT='REACH-S5394'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const char *floor = strcmp(from, "search_from") ? isl_back_floor(cx) : "";'
SAB_AFTER='    const char *floor = "";   /* SABOTAGE S5394 */'
