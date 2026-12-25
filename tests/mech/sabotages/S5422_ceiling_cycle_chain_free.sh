# S5422 (lane ceiling3, 2026-12-24) -- K236, r358: ACTIVATIONS THAT SHARE A BYTE ARE PRICED AS ONE.
#
# A calls B with nothing consumed, so one byte pays for both.
# Witness: A = 14 choices and B, B = 14 choices, a, A (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5422-ceiling-cycle-chain-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="an activation called with no byte consumed leaves its caller out of the byte price"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                byte += all;'
SAB_AFTER='                byte = all;   /* SABOTAGE S5422 */'
