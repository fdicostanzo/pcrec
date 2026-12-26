# S5536 -- [caret U-A3] `sides_of` does not read the context row `present`.
#
# WHAT IT BREAKS. A machine reads `^` off its start flags alone: a reverse machine never finds one, a forward one finds it at every start state of offset 0 only.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, ANSWERS.
SAB_ID="S5536-sides-ignore-present"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='`sides_of` does not read the context row `present`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5536."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='m->present_bit >= 0 ? !(sd.left >> m->present_bit & 1u)
                 : m->reverse'
SAB_AFTER='/* SABOTAGE S5536 */ m->reverse'
