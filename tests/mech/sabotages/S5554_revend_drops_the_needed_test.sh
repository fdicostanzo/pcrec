# S5554 -- [caret U-A3] a pattern that moved to the one-pass search is read back from the text's end though that drops its test for a needed byte.
#
# WHAT IT BREAKS. `(?:^|\s)#(\w+)$` on `a` repeated reads the whole text, 125 times today's instructions (r385 F1).
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, PRICES and SHAPES.
SAB_ID="S5554-revend-drops-the-needed-test"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a pattern that moved to the one-pass search is read back from the text'\''s end though that drops its test for a needed byte'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5554."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (rev_end_drops_test(s->cx)) return false;                       /* R5 */'
SAB_AFTER='    if (0 && rev_end_drops_test(s->cx)) return false;                  /* SABOTAGE S5554 */'
