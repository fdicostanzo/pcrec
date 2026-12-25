#!/usr/bin/env bash
# S5418 (D232, lane needbyte5; review r357 F2) -- THE MOVED WALK STARTS 2 BYTES TOO LATE: the
# character walk goes back 2 bytes less than K from the found word, the stamp left right, so
# `\b\w{2}foo` behind two 4-byte letters is lost. Detector: tests/utf8/start_moves.py (arm
# startbnd), its row over the tokens FULL.
SAB_ID='S5418-char_walk_handoff_stops_short'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='startbnd'
SAB_DESC='the start of a character walk goes back 2 bytes less than the longest distance from a match start to the found word'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5418.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern "(*UCP)\\b\\w{2}foo" && grep -q "define RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o.c" && ! grep -q "define RX_REQ_HANDOFF \"none\"" "$REACH_TMP/o.c" && echo REACH-S5418'
SAB_REACH_EXPECT='REACH-S5418'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                                  const char *lenvar)
{
    const PfBound kb = req_handoff_k(cx);
    long long k = kb.v;'
SAB_AFTER='                                  const char *lenvar)
{
    const PfBound kb = req_handoff_k(cx);
    long long k = kb.v - (cx->job->dfa.island && kb.v > 2 ? 2 : 0);   /* SABOTAGE S5418 */'
