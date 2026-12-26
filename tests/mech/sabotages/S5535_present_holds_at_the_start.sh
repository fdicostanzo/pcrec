# S5535 -- [caret U-A3] the context row `present` answers at offset 0 as well: no `^` ever holds.
#
# WHAT IT BREAKS. A wrong answer: every match that begins at `^` is lost.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, ANSWERS.
SAB_ID="S5535-present-holds-at-the-start"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the context row `present` answers at offset 0 as well: no `^` ever holds'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5535."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='!(sd.left >> m->present_bit & 1u)'
SAB_AFTER='/* SABOTAGE S5535 */ false'
