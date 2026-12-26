# S5499 -- [caret U-A2] the second run counts as a return of `--tune`.
#
# WHAT IT BREAKS. The artifact says it was built at another position than the one asked for: the one field that held both meanings before.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-pfc and the other compiles whose first run ended: the artifact is not the default's.
SAB_ID="S5499-second-run-stamps-a-returned-tune"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the second run counts as a return of `--tune`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5499."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        run.notes_said = run.one_pass_denied = true;
'
SAB_AFTER='        run.notes_said = run.one_pass_denied = run.tune_returned = true;   /* SABOTAGE S5499 */
'
