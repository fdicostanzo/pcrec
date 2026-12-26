# S5539 -- [caret U-A3] the reverse NFA of the one-pass search is built without the row's `present`.
#
# WHAT IT BREAKS. The reverse builder refuses it as an internal error.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5539-reverse-nfa-without-present"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the reverse NFA of the one-pass search is built without the row'\''s `present`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5539."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                rev_lo.present = scan->present;
'
SAB_AFTER='            /* SABOTAGE S5539 */
'
