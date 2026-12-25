# S5414 ([ENG-TDFA] U4a, lane capu4a, 2026-12-24) -- A READER OF THE FINISHER's ROUTE STATES NO ASKER.
#
# Both askers answer alike until the captures split (U4d), so a WRONG asker is
# invisible here; an UNSTATED one must not be, and is an internal error.
SAB_ID='S5414-finish-route-asker-unstated'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='anchoredmatch'
SAB_DESC='dfa_match_of asks the finisher'"'"'s route with CAND_ASK_UNSTATED: every DFA artifact is an internal error'
SAB_DOC_FIGURE='docs/dev/lanes/capu4a_report.md, "Checks run". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5414'
SAB_REACH='"$PCREC" -p rx -o "$REACH_TMP/o.c" --pattern "abc" && grep -q "define RX_ENGINE \"dfa\"" "$REACH_TMP/o.c" && echo REACH-DFA-ARTIFACT'
SAB_REACH_EXPECT='REACH-DFA-ARTIFACT'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='                  .route = cand_finish_of(cx, CAND_ASK_CALLER), .asker = CAND_ASK_CALLER,'
SAB_AFTER='                  .route = cand_finish_of(cx, CAND_ASK_UNSTATED), .asker = CAND_ASK_CALLER,   /* SABOTAGE S5414 */'
