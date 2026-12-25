# S5425 (lane ceiling3, 2026-12-24) -- K236, r358: AN INNER LOOP STARTS ITS FIRST ITERATION FOR NOTHING.
#
# One byte pays for the outer iteration and for the inner one.
# Witness: A = a(?:<9>(?:<9>A)+)* (tests/vm/ceiling_check.py, "the price of a cycle").
SAB_ID="S5425-ceiling-inner-loop-first-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the first byte of a concatenation does not carry the loop behind an empty head"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (empty && r.first > acc->first) acc->first = r.first;'
SAB_AFTER='    (void)empty;   /* SABOTAGE S5425 */'
