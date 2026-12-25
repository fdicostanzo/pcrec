# S5429 (lane ceiling3, 2026-12-24) -- K236, r358: A CALL BACK FROM INSIDE A LOOKAROUND GETS A FINITE PRICE.
#
# The activation inside reads bytes that the one behind it reads again.
# Witness: A = <3>a(*napla:A?)A? (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5429-ceiling-look-recursion-priced"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a recursion that goes through a lookaround is priced once per byte"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.empty = c->recurs ? VM_COST_MOST : all'
SAB_AFTER='.empty = all   /* SABOTAGE S5429 */'
