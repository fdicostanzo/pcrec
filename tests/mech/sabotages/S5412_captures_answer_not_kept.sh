# S5412 ([ENG-TDFA] U4a, lane capu4a, 2026-12-24) -- THE CAPTURES ROW KEEPS NO ANSWER.
#
# The `rec` column is what hands the row's verdict to its readers. Without it
# the record stays CAPV_UNWRITTEN, which selection refuses by name: a reader
# never sees a default.
SAB_ID='S5412-captures-answer-not-kept'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='core'
SAB_DESC='the `captures` row of analyses[] names no record, so its verdict never reaches EngineFit.caps_verdict: every compile is an internal error'
SAB_DOC_FIGURE='docs/dev/lanes/capu4a_report.md, "Checks run". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5412'
SAB_REACH='"$PCREC" -p rx -o "$REACH_TMP/o.c" --pattern "abc" && echo REACH-CAPTURES-RECORD'
SAB_REACH_EXPECT='REACH-CAPTURES-RECORD'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    { "captures", forces_captures, false, false, REC_CAPTURES },'
SAB_AFTER='    { "captures", forces_captures, false, false, REC_NONE },   /* SABOTAGE S5412 */'
