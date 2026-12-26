#!/usr/bin/env bash
# S4940 (review r293 C1, lane keepbyte3) -- THE LONE-TEST ROW ASKS ON ITS OWN, as it did before the review. No artifact byte and no answer moves;
# the detector (arm candoracle) is the count of asks one walk makes,
# tests/codegen/run_cand_oracle.sh [cand-oracle-asks].
SAB_ID='S4940-lone-test-asks-past-record'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='candoracle'
SAB_DESC='lone-test asks the kit itself instead of reading the reply dominated kept; one ask more a walk'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4940.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "<[^>]+>" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-PAST-DOMINATED'
SAB_REACH_EXPECT='REACH-PAST-DOMINATED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return req_walk_pres(s, REQ_ASK_FRONT, NULL, NULL)->pres_lone;'
SAB_AFTER='    mf_class *cls = pcrec_arena_alloc(&s->cx->arena, sizeof *cls);   /* SABOTAGE S4940 */
    req_pres_ask(s->cx, REQ_ASK_FRONT, NULL, cls);
    return cls->pres_lone;'

# RE-AIMED 2026-12-25 (lane k262fix2, r379), intent re-verified: the ask names its statement (`ReqAsk`); the plant is unchanged.
