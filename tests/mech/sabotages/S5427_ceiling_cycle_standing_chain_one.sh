# S5427 (lane ceiling3, 2026-12-24) -- K236, r358: A CHAIN OF STANDING ACTIVATIONS IS PRICED AS ITS LAST.
#
# A and B both stand at the end of the subject.
# Witness: A = <24>B, B = <24>a(?:A|) (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5427-ceiling-cycle-standing-chain-one"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="only one of the activations that stand at one position is in the peak"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='stand = pcrec_sat_add(stand, all, VM_COST_MOST);'
SAB_AFTER='stand = all;   /* SABOTAGE S5427 */'
