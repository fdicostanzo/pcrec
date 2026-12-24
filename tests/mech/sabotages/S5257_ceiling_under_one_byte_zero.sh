# S5257 (lane stampabi, 2026-12-23) -- K209: A LIMIT UNDER ONE BYTE IS DROPPED.
#
# `vm_plan_ceiling` loses its floor, so an artifact whose smaller array holds
# less than one byte's worth stamps 0, "no ceiling", over a limit it has. Only
# the [K209] cells of run_vm_tests.sh read it. Answers do not move.
SAB_ID="S5257-ceiling-under-one-byte-zero"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="vm"
SAB_DESC="vm_plan_ceiling returns the bare quotient, 0 where one byte costs more than the capacity"
SAB_DOC_FIGURE="PREDICTED: vm [K209] red on the k209nest and k209onearm cells."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (most < 2 || most == LLONG_MAX) return 1;'
SAB_AFTER='    if (most < 2 || most == LLONG_MAX) return most < 2 ? most : 1;   /* SABOTAGE S5257 */'
