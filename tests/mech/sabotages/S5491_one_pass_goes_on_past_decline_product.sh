# S5491 -- [caret U-A2] a one-pass run goes on past the ladder row `decline-product`.
#
# WHAT IT BREAKS. The run ships a compile made for the one-pass search where today's compile owns the answer.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-product: no FIRSTRUN line names the row.
SAB_ID="S5491-one-pass-goes-on-past-decline-product"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run goes on past the ladder row `decline-product`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5491."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ .name = "decline-product", .deny = 0, .degrading = false,
      .applies = fit_decline_product_applies, .act = FIT_DECLINE_PRODUCT,
      .on = FIT_L_OVERFLOW | FIT_L_SIZE, .fof = FIT_FOF_OUT,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, PCREC_NO_LONG_LOOKAROUND_DFA,
                FIT_CARRY_LOOKWHY, false, false, FIT_COMP_KEEP },
      .cells = { { ESEL_DECLINED_LOOK_DFA, ESEL_DECLINED_LOOK_DFA }, PFLW_PASS, NULL, true },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS'
SAB_AFTER='{ .name = "decline-product", .deny = 0, .degrading = false,
      .applies = fit_decline_product_applies, .act = FIT_DECLINE_PRODUCT,
      .on = FIT_L_OVERFLOW | FIT_L_SIZE, .fof = FIT_FOF_OUT,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, PCREC_NO_LONG_LOOKAROUND_DFA,
                FIT_CARRY_LOOKWHY, false, false, FIT_COMP_KEEP },
      .cells = { { ESEL_DECLINED_LOOK_DFA, ESEL_DECLINED_LOOK_DFA }, PFLW_PASS, NULL, true },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON /* SABOTAGE S5491 */'
