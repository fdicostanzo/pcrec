# S5366 (lane ceiling, 2026-12-24) -- K236: THE PER-BYTE FIGURE IS STAMPED AS IT IS.
#
# `vm_plan_ceiling` keeps the quotient whatever the constant part is, the state
# K236 was filed on: `(?:(a)?){4000}x` promises 768 bytes and gives up on one.
SAB_ID="S5366-ceiling-never-lowered"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the stamped ceiling is never lowered to what the arrays hold"
SAB_DOC_FIGURE="ceiling:1fail/0pass -- DETECTED (2026-12-24)"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (n < most) caps->ceiling = n;'
SAB_AFTER='        if (n < 1) caps->ceiling = n;   /* SABOTAGE S5366 */'
