# S5562 -- [caret U-A3] a split part is read back from the text's end though its whole pattern's test for a needed byte is lost by it.
#
# WHAT IT BREAKS. `^#x|\n(?m:^)#\w+$` on `a` repeated reads the whole text, 136 times today's instructions.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES and PRICES.
SAB_ID="S5562-revend-in-a-part-drops-the-needed-test"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a split part is read back from the text'\''s end though its whole pattern'\''s test for a needed byte is lost by it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5562."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                                           : w == PCREC_WHOLE_NEEDS_SOME;'
SAB_AFTER='                                           : false && w == PCREC_WHOLE_NEEDS_SOME;   /* SABOTAGE S5562 */'
