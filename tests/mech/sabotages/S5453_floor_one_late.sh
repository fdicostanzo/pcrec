#!/usr/bin/env bash
# S5453 (D208 add. 10, lane backfloor) -- THE FLOOR IS ONE BYTE LATE (src/gen/emit_dfa.c, `rev_floor_of`): a match that
# begins exactly at the jump loses its first byte. Detector: tests/litscan/rev_floor.rxt.
SAB_ID='S5453-floor_one_late'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/litscan/rev_floor.rxt'
SAB_DESC='the reverse pass stops one byte after the position the forward scan started at'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5453.'
SAB_REACH='"$PCREC" --features all -p rx -e byte -o "$REACH_TMP/o.c" --pattern "\\bkey=[a-z]+" && grep -qF "search_from = handoff_position;" "$REACH_TMP/o.c" && echo REACH-S5453'
SAB_REACH_EXPECT='REACH-S5453'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_cx_xhas(cx, PCREC_XKEY(REV_FLOOR)) ? "search_from" : from;'
SAB_AFTER='    return pcrec_cx_xhas(cx, PCREC_XKEY(REV_FLOOR)) || !strcmp(from, "search_from") ? "search_from" : "handoff_position + 1";   /* SABOTAGE S5453 */'
