# S5426 (lane ceiling3, 2026-12-24) -- K236, r358: THE ACTIVATION THAT FINDS NO BYTE IS FREE.
#
# At the end of the subject the last call pushes its choices and fails.
# Witness: A = <14>a(?:A|) (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5426-ceiling-cycle-last-activation-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the activations that stand at one position are not in the peak"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='stand = pcrec_sat_add(stand, all, VM_COST_MOST);'
SAB_AFTER='stand = 0;   /* SABOTAGE S5426 */'
