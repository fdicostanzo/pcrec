# S5852 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A set that moves to another register is not copied there (design plant `nocopy`).
# Meant for `(a)?(.)*.` (tests/captures/finish_pops.py).
SAB_ID="S5852-finish-copies-left-out"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a set that moves to another register is not copied there (design plant `nocopy`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5852"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(a)?(.)*." 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (o[2] == dst && !o[3]) continue;'
SAB_AFTER='continue;   /* SABOTAGE S5852 */'
