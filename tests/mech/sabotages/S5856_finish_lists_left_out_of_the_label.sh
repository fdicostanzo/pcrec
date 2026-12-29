# S5856 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- The minimizer does not look at the operation lists: states that write different things merge (design plant `label`).
# Meant for `(?:.b|(a))*(a)` (tests/captures/finish_pops.py).
SAB_ID="S5856-finish-lists-left-out-of-the-label"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="finish"
SAB_DESC='the minimizer does not look at the operation lists: states that write different things merge (design plant `label`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5856"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(?:.b|(a))*(a)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (pcrec_dfa_has_ops(d)) {'
SAB_AFTER='if (pcrec_dfa_has_ops(d) && !d->org) {   /* SABOTAGE S5856 */'
