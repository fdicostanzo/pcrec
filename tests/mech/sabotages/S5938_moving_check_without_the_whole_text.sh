# S5938 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- The artifact of the whole text is never built, and the column is left out.
# Meant for `(\w+)=(\d+)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5938-moving-check-without-the-whole-text"
SAB_FILE="tests/captures/fixed_check.py"
SAB_SUITES="moving"
SAB_DESC=$'the artifact of the whole text is never built, and the column is left out'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5938"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(\\\\w+)=(\\\\d+)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    wrc, _, _ = t.emit(\'wh\','
SAB_AFTER=$'    wrc, _, _ = 1, \'\', \'\' or t.emit(\'wh\','
