# S5878 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- The retry has starts of its own only where the start at offset 0 can match empty.
# Red on `(?:(?<=a)|(b))` (tests/captures/finish_pops.py).
SAB_ID="S5878-finish-retry-only-where-offset-0-can-match-empty"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='the retry has starts of its own only where the start at offset 0 can match empty'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5878"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(?:(?<=a)|(b))" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (empty) org_starts(cx, nfa, d, ne, 1,'
SAB_AFTER='if (org_accepts(d, o->start[0][0])) org_starts(cx, nfa, d, ne, 1,   /* SABOTAGE S5878 */
       '
