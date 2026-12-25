# S5407 (lane ceiling2, 2026-12-24) -- K236, r350: A LINKED CALL'S FRAME IS NOT CHARGED.
#
# The frame outlives the call.
# Witness: `(?&v){280} under -fno-splice-calls` (tests/vm/ceiling_check.py).
SAB_ID="S5407-ceiling-call-frame-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a linked call's own frame is left out of what the frames hold"
SAB_DOC_FIGURE="ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cost_charge(c, a->u.call.link != CALL_SPLICE,
'
SAB_AFTER='    c->frames += a->u.call.link != CALL_SPLICE;   /* SABOTAGE S5407 */
    cost_charge(c, 0,
'
