# S5416 ([ENG-TDFA] U4a, r359 REC-1, lane capu4a2, 2026-12-24) -- TWO ROWS NAME ONE RECORD.
#
# `look-declined` runs BEFORE `captures`, so the later row overwrites the
# planted write and every answer is unchanged: only the loop's once-only count
# can see it. Without that refusal the last row wins silently.
SAB_ID='S5416-two-rows-one-record'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='core'
SAB_DESC='the `look-declined` row of analyses[] also records into the captures slot: the slot is written twice and every compile is an internal error'
SAB_DOC_FIGURE='docs/dev/lanes/capu4a2_report.md, "Checks run". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5416'
SAB_REACH='"$PCREC" -p rx -o "$REACH_TMP/o.c" --pattern "abc" && echo REACH-CAPTURES-RECORD'
SAB_REACH_EXPECT='REACH-CAPTURES-RECORD'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    { "look-declined", forces_look_declined, false, false, REC_NONE },'
SAB_AFTER='    { "look-declined", forces_look_declined, false, false, REC_CAPTURES },   /* SABOTAGE S5416 */'
