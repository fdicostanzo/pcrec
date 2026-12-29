# S5857 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- The minimizer does not look at the final readings: states whose ends read different values merge (design plant `finpart`).
# Meant for `(.)?.*` (tests/captures/finish_pops.py).
SAB_ID="S5857-finish-readings-left-out-of-the-partition"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="finish"
SAB_DESC='the minimizer does not look at the final readings: states whose ends read different values merge (design plant `finpart`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5857"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(.)?.*" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    refine_by_reading(&p, d, key, members);'
SAB_AFTER='    if (!d->org) refine_by_reading(&p, d, key, members);   /* SABOTAGE S5857 */'
