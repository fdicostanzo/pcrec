# S5435 (lane ceiling4, 2026-12-25) -- K236, r358: A FINISHED ACTIVATION IS SPREAD OVER ITS BYTES ROUNDED DOWN.
#
# Entries that do not divide by the least width leave a remainder that is still on the arrays.
# Witness: `TREE` in tests/vm/ceiling_check.py, six finished activations for each open one.
SAB_ID="S5435-ceiling-finished-activation-rounded-down"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the price of a finished activation is rounded down"
SAB_DOC_FIGURE="ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='const long long over = (all + own - 1) / own;'
SAB_AFTER='const long long over = all / own;   /* SABOTAGE S5435 */'
