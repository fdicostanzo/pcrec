# S5879 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- An empty match at the last newline or the end of the text does not count for the retry starts.
# Red on `(?:$|(\n))` (tests/captures/finish_pops.py).
SAB_ID="S5879-finish-empty-match-at-the-end-not-seen"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='an empty match at the last newline or the end of the text does not count for the retry starts'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5879"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(?:\$|(\\n))" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='s >= 0 && w < d->natoms + 2; w++'
SAB_AFTER='s >= 0 && w < d->natoms /* SABOTAGE S5879 */; w++'
