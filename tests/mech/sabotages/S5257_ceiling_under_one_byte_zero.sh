# S5257 (lane stampabi, 2026-12-23) -- K209: A LIMIT UNDER ONE BYTE IS DROPPED.
#
# `vm_ceiling` loses its floor, so an array that holds less than one byte's
# worth rounds to 0, the caller reads that as "this array sets no limit", and
# the OTHER array's larger figure is stamped: an over-promise (3 for 1). Where
# both round to 0 the caller's own floor still answers 1, so only the one-arm
# [K209] cell of run_vm_tests.sh sees it. Answers do not move.
SAB_ID="S5257-ceiling-under-one-byte-zero"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="vm"
SAB_DESC="vm_ceiling returns the bare quotient, 0 where one byte costs more than the capacity"
SAB_DOC_FIGURE="PREDICTED: vm [K209] red on the k209onearm cell alone."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return cap < per ? 1 : cap / per;'
SAB_AFTER='    return cap / per;   /* SABOTAGE S5257 */'
