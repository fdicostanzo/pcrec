# S5368 (lane ceiling, 2026-12-24) -- K236: A RECURSION THAT NEEDS NO BYTE IS PRICED AS IF IT DID.
#
# The order of the members that call with nothing consumed does not exist, and
# the price is taken without it: `((?=a|b)(?1)?(a)|b)` promises bytes again.
SAB_ID="S5368-ceiling-zero-byte-recursion-priced"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a cycle that can go round with no byte consumed gets a finite price"
SAB_DOC_FIGURE="ceiling:1fail/0pass -- DETECTED (2026-12-24)"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const bool ends = vm_zero_order(v, zero, n, order);'
SAB_AFTER='    const bool ends = vm_zero_order(v, zero, n, order) || n > 0;   /* SABOTAGE S5368 */'
