# S5403 (lane ceiling2, 2026-12-24) -- K236, r350: THE COUNTER'S WRITE A TRIP IS NOT CHARGED.
#
# The counter rung trails its count once a trip.
# Witness: `(?:(?>)|a){30}(?:(?>b|a))*` (tests/vm/ceiling_check.py).
SAB_ID="S5403-ceiling-counter-trips-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the counted loop's own trail writes are left out"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (v->hold_whole) own.once += trips; else own.each += trips > 0;'
SAB_AFTER='(void)trips;   /* SABOTAGE S5403 */'
