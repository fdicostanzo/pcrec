# S5880 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- The last required pass of a greedy loop is a copy of its own.
# Red on `(?:\b()|(a))+b` (tests/captures/finish_pops.py).
SAB_ID="S5880-finish-greedy-last-required-pass-is-a-copy"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="finish"
SAB_DESC='the last required pass of a greedy loop is a copy of its own'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5880"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(?:\\b()|(a))+b" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='const bool once = b->lower->marks && rmax < 0 && rmin > 0;'
SAB_AFTER='const bool once = b->lower->marks && rmax < 0 && rmin > 0 && !a->u.rep.greedy;   /* SABOTAGE S5880 */'
