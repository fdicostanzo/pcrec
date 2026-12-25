# S5257 (lane stampabi, 2026-12-23) -- K209: A LIMIT UNDER ONE BYTE IS DROPPED.
#
# `vm_plan_ceiling` loses its floor, so an artifact whose smaller array holds
# less than one byte's worth stamps 0, "no ceiling", over a limit it has. The
# [K209] cells of run_vm_tests.sh read it. Under the `ceiling` arm it was red by
# a population floor alone until that check ran stamp-0 artifacts too (r358 F7);
# now by give-ups. Answers do not move.
SAB_ID="S5257-ceiling-under-one-byte-zero"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="vm"
SAB_DESC="vm_plan_ceiling returns the bare quotient, 0 where one byte costs more than the capacity"
SAB_DOC_FIGURE="vm 2fail/60pass ([K209], the k209nest and k209onearm cells)"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (per_byte < 1 || per_byte == LLONG_MAX) per_byte = 1;'
SAB_AFTER='        if (per_byte == LLONG_MAX) per_byte = 1;   /* SABOTAGE S5257 */'
