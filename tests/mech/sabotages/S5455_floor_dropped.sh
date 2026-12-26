#!/usr/bin/env bash
# S5455 (D208 add. 10, lane backfloor) -- NO FLOOR AT ALL (`rev_floor_of`): both reverse passes read back to the caller's start. No
# answer moves: the `back` cells of tests/litscan/gate_growth.py (arm memfnreach) count the bytes.
SAB_ID='S5455-floor_dropped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the reverse pass goes back to the caller'\''s start over all the text the jump skipped'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5455.'
SAB_REACH='"$PCREC" --features all -p rx -e byte -o "$REACH_TMP/o.c" --pattern "\\bkey=[a-z]+" && grep -qF "search_from = handoff_position;" "$REACH_TMP/o.c" && echo REACH-S5455'
SAB_REACH_EXPECT='REACH-S5455'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_cx_xhas(cx, PCREC_XKEY(REV_FLOOR)) ? "search_from" : from;'
SAB_AFTER='    (void)cx; (void)from; return "search_from";   /* SABOTAGE S5455 */'
