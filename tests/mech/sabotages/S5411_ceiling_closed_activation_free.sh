# S5411 (lane ceiling2, 2026-12-24) -- K236, r350: A FINISHED ACTIVATION'S CLOSING WRITES ARE NOT CHARGED.
#
# The restore and the group's close are trailed after the call returns.
# Witness: `(a(?:(?1)|))(?:a|ab|b)*c` (tests/vm/ceiling_check.py).
SAB_ID="S5411-ceiling-closed-activation-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a recursion's finished activations are priced as if still open"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='byte = live > over ? live : over;'
SAB_AFTER='byte = live; (void)over;   /* SABOTAGE S5411 */'
