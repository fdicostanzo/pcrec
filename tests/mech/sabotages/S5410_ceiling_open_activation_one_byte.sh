# S5410 (lane ceiling2, 2026-12-24) -- K236, r350: AN OPEN ACTIVATION IS PRICED OVER BYTES IT HAS NOT READ.
#
# While the inner call runs, only the bytes before it are consumed.
# Witness: `a(?:|x)(?:|x)(?:|x)(?R)?bbbb` (tests/vm/ceiling_check.py).
SAB_ID="S5410-ceiling-open-activation-one-byte"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a recursion's live activations are paid by the bytes that follow the call"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='byte = live > over ? live : over;'
SAB_AFTER='byte = over; (void)live;   /* SABOTAGE S5410 */'
