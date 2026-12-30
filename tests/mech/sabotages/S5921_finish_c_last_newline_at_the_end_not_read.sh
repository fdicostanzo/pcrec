# S5921 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- At the match's end a newline that only the last one can be has no reading.
# Meant for `(?:(a)$|(a)(?!\n))` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5921-finish-c-last-newline-at-the-end-not-read"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'at the match\'s end a newline that only the last one can be has no reading'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5921"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:(a)$|(a)(?!\\\\n))\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        const int v = c == nl && read[c] < 0 ? last : read[c];\n'
SAB_AFTER=$'        const int v = read[c];   /* SABOTAGE S5921 */\n'
