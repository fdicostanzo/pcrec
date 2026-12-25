#!/usr/bin/env bash
# S5457 (D208 add. 10, lane backfloor) -- THE FLOOR FOLLOWS THE RE-ENTRY (`emit_req_landmark_move`): it moves to the LAST jump, with a
# match begun before it still in flight. Detector: the first block and the family of tests/litscan/rev_floor.rxt.
SAB_ID='S5457-floor_at_last_landing'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/litscan/rev_floor.rxt'
SAB_DESC='each jump of the forward scan moves the reverse pass'\''s floor with it, so a match begun before the last jump reports a later start'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5457.'
SAB_REACH='"$PCREC" --features all -p rx -e byte -o "$REACH_TMP/o.c" --pattern "(?<=YZQW)(?:bYZQW)*[^b]" && grep -qF "search_from = handoff_position;" "$REACH_TMP/o.c" && echo REACH-S5457'
SAB_REACH_EXPECT='REACH-S5457'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (f) pf_emit_ofs_reseed(c, f, dfa_fragf(cx, "%s        ", ind));
    pcrec_sb_printf(c, "%s    }\n", ind);'
SAB_AFTER='    if (f) pf_emit_ofs_reseed(c, f, dfa_fragf(cx, "%s        ", ind));
    if (f && cand_finish_of(cx, CAND_ASK_BODY) != CAND_ROUTE_VM)
        pcrec_sb_printf(c, "%s        handoff_position = %s;\n", ind, pos);   /* SABOTAGE S5457 */
    pcrec_sb_printf(c, "%s    }\n", ind);'
