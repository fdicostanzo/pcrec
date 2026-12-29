# S5866 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A walk stops early where two ends it can still reach read different values.
# Meant for `(?:abc|(a))` (tests/captures/finish_pops.py).
SAB_ID="S5866-finish-early-end-with-two-readings"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a walk stops early where two ends it can still reach read different values'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5866"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(?:abc|(a))" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (t == NONE || t == settled[s]) continue;'
SAB_AFTER='if (t == NONE || settled[s] >= 0) continue;   /* SABOTAGE S5866 */'
