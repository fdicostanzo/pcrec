# S5369 (lane ceiling, 2026-12-24) -- K236: A LOOKAROUND'S GROWING BODY IS PRICED FOR ONE BYTE.
#
# The body reads the whole rest of the subject at each iteration of a loop
# round it, and its trail stays: `(?:(?=(?:(a)|b)*)[ab])*` is not linear.
SAB_ID="S5369-ceiling-lookaround-body-one-byte"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a lookaround's body is priced as if it read one byte"
SAB_DOC_FIGURE="ceiling:1fail/0pass -- DETECTED (2026-12-24)"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='pcrec_sat_mul(h[i]->per, v->hold_len, VM_COST_MOST)'
SAB_AFTER='h[i]->per   /* SABOTAGE S5369 */'
