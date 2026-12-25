#!/usr/bin/env bash
# S5395 (D232, lane needbyte4) -- THE TRACE BUILD ASKS A MACHINE THAT IS NOT THERE: the pick shadow prices NEXT's
# start set on the character walk, which has a hand-off and no NEXT; the traced compiler stops at an internal error.
# Detector: tests/memfn/run_pres_picks.sh's witness (*UCP)\bfoo\b (arm candoracle).
SAB_ID='S5395-pick_shadow_prices_the_char_walk'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='candoracle'
SAB_DESC='the trace build pick shadow prices a start set of the byte machine on the character walk, which holds none'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5395.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern "(*UCP)\\bfoo\\b" && grep -q "define RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o.c" && ! grep -q "define RX_REQ_HANDOFF \"none\"" "$REACH_TMP/o.c" && echo REACH-S5395'
SAB_REACH_EXPECT='REACH-S5395'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_artifact_has_dfa_scan(cx) && cand_body_next(cx) &&'
SAB_AFTER='            pcrec_artifact_has_dfa_scan(cx) &&   /* SABOTAGE S5395 */'
