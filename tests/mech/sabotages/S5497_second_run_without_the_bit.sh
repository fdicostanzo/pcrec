# S5497 -- [caret U-A2] the second run is a one-pass run again.
#
# WHAT IT BREAKS. It ends as the first did, and the compile has no answer.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), every row that ends the run: the lever arm refuses.
SAB_ID="S5497-second-run-without-the-bit"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the second run is a one-pass run again'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5497."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        run.notes_said = run.one_pass_denied = true;
'
SAB_AFTER='        run.notes_said = true;   /* SABOTAGE S5497 */
'
