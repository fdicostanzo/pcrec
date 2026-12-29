# S5851 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A position is written one byte early (design plant `late`, in the other direction).
# Meant for `(a*)(b*)` (tests/captures/finish_pops.py).
SAB_ID="S5851-finish-writes-one-byte-early"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a position is written one byte early (design plant `late`, in the other direction)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5851"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(a*)(b*)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='o[3] = v - (e->from >= 0) - p;'
SAB_AFTER='o[3] = v - (e->from >= 0) - p - 1;   /* SABOTAGE S5851 */'
