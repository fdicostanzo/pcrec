# S5428 (lane ceiling3, 2026-12-24) -- K236, r358: AN OPEN ACTIVATION IS SPREAD OVER ITS LEADING BYTES ROUNDED DOWN.
#
# 13 entries over two bytes are 7 a byte, not 6.
# Witness: A = <11>ab(?:A|)bb (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5428-ceiling-cycle-lead-rounded-down"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the price of an open activation is rounded down"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='(all - shut + lead - 1) / lead;'
SAB_AFTER='(all - shut) / lead;   /* SABOTAGE S5428 */'
