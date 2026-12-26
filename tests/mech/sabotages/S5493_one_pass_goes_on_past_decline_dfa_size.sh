# S5493 -- [caret U-A2] a one-pass run goes on past the ladder row `decline-dfa-size`.
#
# WHAT IT BREAKS. The run ships a compile made for the one-pass search where today's compile owns the answer.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-decline and 2-part: no FIRSTRUN line names the row.
SAB_ID="S5493-one-pass-goes-on-past-decline-dfa-size"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run goes on past the ladder row `decline-dfa-size`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5493."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ .name = "decline-dfa-size",   .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_decline_dfa_applies, .act = FIT_DECLINE_DFA, .on = FIT_L_SIZE,
      .sets = { FIT_DD_SET, FIT_CR_TO_NONE, FIT_SDR_KEEP, 0, FIT_CARRY_SIZEWHY, false, false,
                FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS'
SAB_AFTER='{ .name = "decline-dfa-size",   .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_decline_dfa_applies, .act = FIT_DECLINE_DFA, .on = FIT_L_SIZE,
      .sets = { FIT_DD_SET, FIT_CR_TO_NONE, FIT_SDR_KEEP, 0, FIT_CARRY_SIZEWHY, false, false,
                FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON /* SABOTAGE S5493 */'
