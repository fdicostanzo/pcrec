# S5909 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- The start is picked by the match's first byte, not by the byte before it.
# Meant for `(?:(?<=a)(b)|(b))` (tests/captures/finish_pops.py).
SAB_ID="S5909-finish-c-start-by-the-byte-at-S"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'the start is picked by the match\'s first byte, not by the byte before it'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5909"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:(?<=a)(b)|(b))\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (n) write_moves(w, m, n, "at - 1", false, false, ind);\n'
SAB_AFTER=$'    if (n) write_moves(w, m, n, "at", false, false, ind);   /* SABOTAGE S5909 */\n'
