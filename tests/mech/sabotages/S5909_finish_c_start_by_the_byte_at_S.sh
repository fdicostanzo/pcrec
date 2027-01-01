# S5909 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- The start is picked by the match's first byte, not by the byte before it.
# Meant for `(?:(?<=a)(b)|(b))` (tests/captures/finish_pops.py).
SAB_ID="S5909-finish-c-start-by-the-byte-at-S"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'the start is picked by the match\'s first byte, not by the byte before it'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5909"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:(?<=a)(b)|(b))\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=2
SAB_BEFORE=$'c[i].nway, "at - 1", false'
SAB_AFTER=$'c[i].nway, "at" /* SABOTAGE S5909 */, false'
