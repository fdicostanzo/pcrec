# S5401 (lane ceiling2, 2026-12-24) -- K236, r350: A CUT GROUP'S MARK IS NOT CHARGED TO THE HOLD.
#
# The mark's trail entry stays after the cut.
# Witness: `(?:(?>)|a){30}(?:(?>b|a))*` (tests/vm/ceiling_check.py).
SAB_ID="S5401-ceiling-atomic-mark-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="an atomic group's trailed mark is left out of what the trail holds"
SAB_DOC_FIGURE="ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cost_charge(c, 0, 1);
    hold_cut(&c->hf);'
SAB_AFTER='    c->trail += 1;   /* SABOTAGE S5401 */
    hold_cut(&c->hf);'
