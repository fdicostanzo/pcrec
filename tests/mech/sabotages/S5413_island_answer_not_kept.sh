# S5413 ([ENG-TDFA] U4a, lane capu4a, 2026-12-24) -- THE ISLAND ROW KEEPS NO ANSWER.
#
# Its slot is then unwritten, which the analysis loop refuses by name after
# the pass: `island_refusals[]` and `Ctx.island_route` never read a default, so
# every compile is an internal error (r359 REC-1).
SAB_ID='S5413-island-answer-not-kept'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='reject'
SAB_DESC='the `island` row of analyses[] names no record, so its slot is written by no row and every compile is an internal error'
SAB_DOC_FIGURE='docs/dev/lanes/capu4a_report.md, "Checks run". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5413'
SAB_REACH='"$PCREC" -p rx -e utf8 --features all -o "$REACH_TMP/o.c" --pattern "(*UCP)^\\bfoo" 2>&1 | grep -qF "beside a word boundary over the Unicode word set" && echo REACH-ISLAND-RECORD'
SAB_REACH_EXPECT='REACH-ISLAND-RECORD'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    { "island", forces_island, true, false, REC_ISLAND },'
SAB_AFTER='    { "island", forces_island, true, false, REC_NONE },   /* SABOTAGE S5413 */'
