# S5934 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- A compound's part whose groups have no walk refuses the pattern instead of the split.
# Meant for `(?:^|,)(\w*)$` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5934-part-without-a-finish-refuses-the-pattern"
SAB_FILE="src/opt/mark_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'a compound\'s part whose groups have no walk refuses the pattern instead of the split'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5934"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:^|,)((a)|ab){0,4000}c$\' 2>&1 | grep -E \'cannot report\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (pcrec_is_part(cx))\n'
SAB_AFTER=$'    if (false && pcrec_is_part(cx))   /* SABOTAGE S5934 */\n'
