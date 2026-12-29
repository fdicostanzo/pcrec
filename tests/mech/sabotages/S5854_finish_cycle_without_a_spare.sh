# S5854 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A cycle of copies does not save the first target's value: the last copy reads the new one.
# Meant for `(.)?(?:(a)|b)*(.)b` (tests/captures/finish_pops.py).
SAB_ID="S5854-finish-cycle-without-a-spare"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC=$'a cycle of copies does not save the first target\'s value: the last copy reads the new one'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5854"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(.)?(?:(a)|b)*(.)b" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (src[i] == d) src[i] = spare;'
SAB_AFTER='if (src[i] == d) src[i] = d;   /* SABOTAGE S5854 */'
