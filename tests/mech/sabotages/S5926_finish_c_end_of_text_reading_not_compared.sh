# S5926 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- The reading at the end of the text is not among those the end compares.
# Meant for `(a)(?:\z()|)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5926-finish-c-end-of-text-reading-not-compared"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'the reading at the end of the text is not among those the end compares'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5926"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)(?:\\\\z()|)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    for (int c = 0; c < d->ncls + 2; c++) {\n        if (read[c] < 0) continue;\n        if (one < 0)'
SAB_AFTER=$'    for (int c = 0; c < d->ncls + 1; c++) {   /* SABOTAGE S5926 */\n        if (read[c] < 0) continue;\n        if (one < 0)'
