# S5871 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- The copy of a group that a call runs keeps the group's marks.
# Meant for `(a)(?1)(b)*` (tests/captures/finish_pops.py).
SAB_ID="S5871-finish-called-copy-with-marks"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="finish"
SAB_DESC=$'the copy of a group that a call runs keeps the group\'s marks'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5871"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(a)(?1)(b)*" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='return b->lower->marks && b->splice_depth == 0 &&'
SAB_AFTER='return b->lower->marks && b->splice_depth >= 0 &&   /* SABOTAGE S5871 */'
