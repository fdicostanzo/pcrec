# S5424 (lane ceiling3, 2026-12-24) -- K236, r358: A CYCLE HAS NO PRICE FOR ITS LOOPS.
#
# An iteration that starts with the call back shares its byte with the activation.
# Witness: A = a(?:<12>A)* (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5424-ceiling-cycle-loop-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the iterations of the loops inside a recursion cost nothing"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (h.per > price[r].loop)  price[r].loop  = h.per;'
SAB_AFTER=';   /* SABOTAGE S5424 */'
