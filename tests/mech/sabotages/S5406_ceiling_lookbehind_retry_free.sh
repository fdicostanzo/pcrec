# S5406 (lane ceiling2, 2026-12-24) -- K236, r350: A LOOKBEHIND'S RETRY FRAME IS NOT CHARGED.
#
# A negative lookbehind holds its own frame and one retry frame at once.
# Witness: `(?:a|ab|b)*(?<!dc?+)` (tests/vm/ceiling_check.py).
SAB_ID="S5406-ceiling-lookbehind-retry-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the retry frames of a lookbehind's branches are left out"
SAB_DOC_FIGURE="ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cost_charge(c, 1 + a->u.look.nbranch, 2 + vm_lb_nvaries(a));'
SAB_AFTER='    cost_charge(c, 1 + a->u.look.nbranch, 2 + vm_lb_nvaries(a));
    c->hf.empty -= a->u.look.nbranch;   /* SABOTAGE S5406 */'
