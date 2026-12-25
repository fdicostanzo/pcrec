# S5400 (lane ceiling2, 2026-12-24) -- K236, r350: A LAZY LOOP'S WAITING FRAME IS NOT CHARGED.
#
# A lazy loop left early keeps the frame that would run another iteration; no byte
# pays for it, so 2100 such loops hold 2100 frames on two bytes.
# Witness: `(?:(?:(a)|bc)*?){2100}x` (tests/vm/ceiling_check.py).
SAB_ID="S5400-ceiling-lazy-frame-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the frame a lazy loop leaves behind costs nothing"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=' + lazy,'
SAB_AFTER=' + 0 * lazy,   /* SABOTAGE S5400 */'
