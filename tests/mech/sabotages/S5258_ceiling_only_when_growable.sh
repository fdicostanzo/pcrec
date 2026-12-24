# S5258 (lane stampabi, 2026-12-23) -- K209: A FIXED NEED OVER THE CAPACITY STAMPS 0.
#
# The ceiling is owed only where the depth grows with the subject, so an
# artifact whose fixed need does not fit its arrays says "no ceiling" and gives
# up on a five-byte match. The [K209] fixed cell of run_vm_tests.sh reads it.
SAB_ID="S5258-ceiling-only-when-growable"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="vm"
SAB_DESC="the ceiling is computed only for a growable cost"
SAB_DOC_FIGURE="PREDICTED: vm [K209] red on the --backtrack-frames=2 cell alone."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!fits) {
        long long a = cost.growable'
SAB_AFTER='    if (cost.growable && !fits) {   /* SABOTAGE S5258 */
        long long a = cost.growable'
