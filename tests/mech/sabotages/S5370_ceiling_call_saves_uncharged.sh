# S5370 (lane ceiling, 2026-12-24) -- K236: A CALL'S PARKED AND RESTORED SLOTS ARE LEFT OUT OF THE BOUND.
#
# `vm_cost` still sizes the trail for them; only the bound the ceiling is held
# to forgets them, so a loop of calls promises more trail than there is.
SAB_ID="S5370-ceiling-call-saves-uncharged"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a call's 2*|W| trail entries are not in the bound the ceiling is held to"
SAB_DOC_FIGURE="ceiling:1fail/0pass -- DETECTED (2026-12-24)"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                2LL * a->u.call.nsave + 2LL * pcrec_call_deliver(a).n);'
SAB_AFTER='                2LL * a->u.call.nsave + 2LL * pcrec_call_deliver(a).n);
    c->ht.empty -= 2LL * a->u.call.nsave;   /* SABOTAGE S5370 */'
