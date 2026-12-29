# S5866 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A walk stops early where two ends it can still reach read different values.
# Meant for `(.)?.*` (tests/captures/finish_pops.py).
SAB_ID="S5866-finish-early-end-with-two-readings"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a walk stops early where two ends it can still reach read different values'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5866"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(.)?.*" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='settled[s] = settled[s] == NONE ? t : MANY;'
SAB_AFTER='settled[s] = settled[s] == NONE ? t : settled[s];   /* SABOTAGE S5866 */'
