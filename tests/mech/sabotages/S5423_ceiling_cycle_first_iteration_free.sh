# S5423 (lane ceiling3, 2026-12-24) -- K236, r358: THE FIRST ITERATION OF AN ACTIVATIONS LOOP IS FREE.
#
# The byte that starts an activation also starts its loop.
# Witness: the same with a loop round each body (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5423-ceiling-cycle-first-iteration-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the first loop iteration of an activation is left out of its byte"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            byte  = pcrec_sat_add(byte, h.first, VM_COST_MOST);'
SAB_AFTER='              /* SABOTAGE S5423 */'
