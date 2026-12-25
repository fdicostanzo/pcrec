# S5420 (lane ceiling3, 2026-12-24) -- K236, r358: A CUT LOOP OF AN EXACT COUNT HOLDS NOTHING FOR THE ITERATION UNDER WAY.
#
# Without the length tests that iteration can start at the end of the subject.
# Witness: `(?:<8>[ab]){12}+..`, no-length-prune (tests/vm/ceiling_check.py).
SAB_ID="S5420-ceiling-cut-loop-under-way-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="an exact-count cut loop is not charged for the iteration under way"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='(opt > 0 || late ? step : 0),'
SAB_AFTER='(opt > 0 ? step : 0),   /* SABOTAGE S5420 */'
