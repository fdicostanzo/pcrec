# S5494 -- [caret U-A2] a one-pass run goes on past the ladder row `refuse`.
#
# WHAT IT BREAKS. A one-pass run's refusal is given as the compile's answer, and today's compile is never asked.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-refuse and 2-syntax: no FIRSTRUN line names the row.
SAB_ID="S5494-one-pass-goes-on-past-refuse"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run goes on past the ladder row `refuse`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5494."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ .name = "refuse",             .deny = 0, .degrading = false, .fof = FIT_FOF_OUT,
      .applies = fit_always, .act = FIT_REFUSE, .on = FIT_L_ALL,
      .sets = FIT_SETS_NONE, .cells = FIT_CELLS_PASS, .ukw = NULL,
      .note = { NULL, NULL }, .retries = 0, .repeat = FIT_REP_FINAL,
      .ends_one_pass = FIT_OP_ENDS'
SAB_AFTER='{ .name = "refuse",             .deny = 0, .degrading = false, .fof = FIT_FOF_OUT,
      .applies = fit_always, .act = FIT_REFUSE, .on = FIT_L_ALL,
      .sets = FIT_SETS_NONE, .cells = FIT_CELLS_PASS, .ukw = NULL,
      .note = { NULL, NULL }, .retries = 0, .repeat = FIT_REP_FINAL,
      .ends_one_pass = FIT_OP_GOES_ON /* SABOTAGE S5494 */'
