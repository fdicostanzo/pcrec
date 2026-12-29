# S5853 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A step's copies run in the order of their targets, not so that each source is read before it is written over (design plant `order`).
# Meant for `^(.+)\W(.+)\W(.+)\W(.+)$` (tests/captures/finish_pops.py).
SAB_ID="S5853-finish-copies-in-the-wrong-order"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC=$'a step\'s copies run in the order of their targets, not so that each source is read before it is written over (design plant `order`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5853"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "^(.+)\\W(.+)\\W(.+)\\W(.+)\$" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='out, order_ops(g, op, n, out));'
SAB_AFTER=$'out,\n                                 ((void)order_ops,   /* SABOTAGE S5853 */\n                                  memcpy(out, op, (size_t)n * PCREC_MO_CELLS * sizeof(int)),\n                                  n * PCREC_MO_CELLS));'
