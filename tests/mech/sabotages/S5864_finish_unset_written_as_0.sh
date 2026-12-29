# S5864 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A register that must say unset is written 0 (design plant `unset0`).
# Meant for `(a)??` (tests/captures/finish_pops.py).
SAB_ID="S5864-finish-unset-written-as-0"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a register that must say unset is written 0 (design plant `unset0`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5864"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(a)??" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ dst, PCREC_MO_CONST, 0, -1 + v - p };'
SAB_AFTER='{ dst, PCREC_MO_CONST, 0, 0 + v - p };   /* SABOTAGE S5864 */'
