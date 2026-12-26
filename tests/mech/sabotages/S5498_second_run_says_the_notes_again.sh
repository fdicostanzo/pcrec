# S5498 -- [caret U-A2] the second run says the request's notes again.
#
# WHAT IT BREAKS. One compile prints its analysis note twice.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-note.
SAB_ID="S5498-second-run-says-the-notes-again"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the second run says the request'\''s notes again'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5498."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        run.notes_said = run.one_pass_denied = true;
'
SAB_AFTER='        run.one_pass_denied = true;   /* SABOTAGE S5498 */
'
