# S5923 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- The start at offset 0 is dropped where only its writes differ from the others'.
# Meant for `(?:^()|)[ab]*c` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5923-finish-c-start-lists-not-compared"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'the start at offset 0 is dropped where only its writes differ from the others\''
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5923"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:^()|)[ab]*c\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'m[0].to == none.to && m[0].list == none.list;'
SAB_AFTER=$'m[0].to == none.to;   /* SABOTAGE S5923 */'
