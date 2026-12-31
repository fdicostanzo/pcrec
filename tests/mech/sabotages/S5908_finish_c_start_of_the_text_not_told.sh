# S5908 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A match at offset 0 is entered by the byte before it, which is not there.
# Meant for `(?:^(a)?|(b)*)$` (tests/captures/finish_pops.py).
SAB_ID="S5908-finish-c-start-of-the-text-not-told"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'a match at offset 0 is entered by the byte before it, which is not there'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5908"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:^(a)?|(b)*)$\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    while (n > 1 && c[n - 2].nway == 1'
SAB_AFTER=$'    if (n > 1) { c[n - 2] = c[n - 1]; n--; }   /* SABOTAGE S5908 */\n    while (n > 1 && c[n - 2].nway == 1'
