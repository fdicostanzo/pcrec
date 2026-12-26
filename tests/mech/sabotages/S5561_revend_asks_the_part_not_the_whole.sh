# S5561 -- [caret U-A3] a split part is not read back from the text's end because the part itself needs a byte.
#
# WHAT IT BREAKS. `^x|\n(?m:^)a$` has no test to lose, and gets a forward search of the whole text (r386 F1).
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5561-revend-asks-the-part-not-the-whole"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a split part is not read back from the text'\''s end because the part itself needs a byte'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5561."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return w == PCREC_WHOLE_NEEDS_UNSTATED ? pcrec_states_needed(cx)'
SAB_AFTER='    return true ? pcrec_states_needed(cx)   /* SABOTAGE S5561 */'
