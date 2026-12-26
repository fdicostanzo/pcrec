# S5538 -- [caret U-A3] the fork does not write the row's `present` to the forward NFA.
#
# WHAT IT BREAKS. The forward machine, the match-here one and the landmark ones are built without the context row.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, ANSWERS.
SAB_ID="S5538-forward-nfa-without-present"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the fork does not write the row'\''s `present` to the forward NFA'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5538."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            cx.job->nfa.lower.present = scan->present;
'
SAB_AFTER='            /* SABOTAGE S5538 */
'
