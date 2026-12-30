# S5910 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A match that ends before the last newline takes the reading of any other newline.
# Meant for `a(?:$()|)` (tests/captures/finish_pops.py).
SAB_ID="S5910-finish-c-last-newline-read-as-any"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'a match that ends before the last newline takes the reading of any other newline'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5910"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'a(?:$()|)\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (nl >= 0 && last >= 0 && read[nl] >= 0 && last != read[nl])\n'
SAB_AFTER=$'    if (false && nl >= 0 && last >= 0 && read[nl] >= 0 && last != read[nl])   /* SABOTAGE S5910 */\n'
