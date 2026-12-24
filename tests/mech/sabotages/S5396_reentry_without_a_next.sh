#!/usr/bin/env bash
# S5396 (D232, lane needbyte4) -- THE CHARACTER WALK IS TAKEN FOR A SCAN THAT RE-ENTERS: NEXT is asked of
# its machine, and the compile stops at an internal error. Detector: needed_level.py (arm memfnreach).
SAB_ID='S5396-reentry_without_a_next'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='"the forward scan re-enters the hand-off" is asked of a body with no NEXT'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5396.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8  -o "$REACH_TMP/o.c" --pattern "(*UCP)\\b\\w{2}foo" && grep -q "define RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o.c" && ! grep -q "define RX_REQ_HANDOFF \"none\"" "$REACH_TMP/o.c" && echo REACH-S5396'
SAB_REACH_EXPECT='REACH-S5396'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!cand_body_next(cx)) return false;'
SAB_AFTER='    /* SABOTAGE S5396 */'
