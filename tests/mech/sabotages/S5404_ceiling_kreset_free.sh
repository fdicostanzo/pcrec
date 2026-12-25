# S5404 (lane ceiling2, 2026-12-24) -- K236, r350: \K'S WRITE IS NOT CHARGED TO THE HOLD.
#
# S87 drops both prices of it; this one the hold alone.
# Witness: `(?:\K|a){30}(?:(?>a|b))*` (tests/vm/ceiling_check.py).
SAB_ID="S5404-ceiling-kreset-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a \\K's trail entry is left out of what the trail holds"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    c->trail = c->ht.empty = 1;'
SAB_AFTER='    c->trail = 1;   /* SABOTAGE S5404 */'
