# S5932 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- --emit-ir has no reason for a DFA artifact whose groups move.
# Meant for `(a)|b` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5932-emit-ir-without-the-moving-row"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC=$'--emit-ir has no reason for a DFA artifact whose groups move'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5932"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)|b\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'{ return cx->job->fit.caps_verdict == CAPV_MOVING; }'
SAB_AFTER=$'{ (void)cx; return false; /* SABOTAGE S5932 */ }'
