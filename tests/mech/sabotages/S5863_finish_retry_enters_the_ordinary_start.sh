# S5863 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- The retry after an empty match starts from the list that was cut at the empty accept (design plant `retry`).
# Meant for `(a)??` (tests/captures/finish_pops.py).
SAB_ID="S5863-finish-retry-enters-the-ordinary-start"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='the retry after an empty match starts from the list that was cut at the empty accept (design plant `retry`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5863"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(a)??" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (empty) org_starts(cx, nfa, d, ne, 1,'
SAB_AFTER=$'(void)ne;   /* SABOTAGE S5863 */\n    if (empty) org_starts(cx, nfa, d, m, 1,'
