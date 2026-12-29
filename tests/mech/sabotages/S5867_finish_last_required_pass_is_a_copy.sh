# S5867 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- X+ in a finish is X and then X*: an empty last required pass no longer ends the loop (ruling R-1).
# Meant for `(?:()|a)+?b` (tests/captures/finish_pops.py).
SAB_ID="S5867-finish-last-required-pass-is-a-copy"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="finish"
SAB_DESC='X+ in a finish is X and then X*: an empty last required pass no longer ends the loop (ruling R-1)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5867"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(?:()|a)+?b" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='const bool once = b->lower->marks && rmax < 0 && rmin > 0;'
SAB_AFTER='const bool once = false;   /* SABOTAGE S5867 */'
