#!/usr/bin/env bash
# S4939 (review r293 C1, lane keepbyte3) -- EVERY FIRST ROW WALKS THE ADMISSION AGAIN. No artifact byte and no answer moves;
# the detector (arm candoracle) is the count of asks one walk makes,
# tests/codegen/run_cand_oracle.sh [cand-oracle-asks].
SAB_ID='S4939-admission-not-kept'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='candoracle'
SAB_DESC='the walk record never holds the admission, so the four handoff rows of FIRST each walk the whole PRESENCE table'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4939.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "<[^>]+>" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-PAST-DOMINATED'
SAB_REACH_EXPECT='REACH-PAST-DOMINATED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        s->walk->admitted = true;'
SAB_AFTER='        s->walk->admitted = false;   /* SABOTAGE S4939 */'
