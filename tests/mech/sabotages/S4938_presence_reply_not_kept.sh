#!/usr/bin/env bash
# S4938 (review r293 C1, lane keepbyte3) -- EVERY PRESENCE ROW ASKS THE KIT AGAIN. No artifact byte and no answer moves;
# the detector (arm candoracle) is the count of asks one walk makes,
# tests/codegen/run_cand_oracle.sh [cand-oracle-asks].
SAB_ID='S4938-presence-reply-not-kept'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='candoracle'
SAB_DESC='the walk record never holds the kit reply, so dominated, lone-test, untestable and set-leads each ask the same question; (\d+)-(\d+) asks four times a walk'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4938.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(\\d+)-(\\d+)" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-PAST-DOMINATED'
SAB_REACH_EXPECT='REACH-PAST-DOMINATED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!w->pres[ask]) {'
SAB_AFTER='    if (1) {   /* SABOTAGE S4938 */'

# RE-AIMED 2026-12-25 (lane k262fix2, r379), intent re-verified: the record holds one reply per statement asked (`ReqAsk`); the plant is unchanged.
