# S5402 (lane ceiling2, 2026-12-24) -- K236, r350: A VARYING LOOKBEHIND BRANCH'S SLOT IS NOT CHARGED.
#
# Each varying branch trails its nearest-start slot once an evaluation.
# Witness: `eight (?<=a{1,3}|b{1,2}|c{1,2})` (tests/vm/ceiling_check.py).
SAB_ID="S5402-ceiling-lookbehind-starts-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the nearest-start writes of a lookbehind are left out of what the trail holds"
SAB_DOC_FIGURE="ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cost_charge(c, 1 + a->u.look.nbranch, 2 + vm_lb_nvaries(a));'
SAB_AFTER='    cost_charge(c, 1 + a->u.look.nbranch, 2 + vm_lb_nvaries(a));
    c->ht.empty -= vm_lb_nvaries(a);   /* SABOTAGE S5402 */'
