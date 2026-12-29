# S5850 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A step's writes of the position, the start or unset are left out: the registers keep what they held (design plant `drop`).
# Meant for `(a*)(b*)` (tests/captures/finish_pops.py).
SAB_ID="S5850-finish-register-writes-left-out"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC=$'a step\'s writes of the position, the start or unset are left out: the registers keep what they held (design plant `drop`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5850"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(a*)(b*)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            memcpy(op + PCREC_MO_CELLS * n++, o, sizeof o);'
SAB_AFTER=$'            if (o[1] == PCREC_MO_REG)   /* SABOTAGE S5850 */\n                memcpy(op + PCREC_MO_CELLS * n++, o, sizeof o);'
