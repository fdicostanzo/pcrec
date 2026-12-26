# S5490 -- [caret U-A2] a one-pass run goes on past the ladder row `sel1-collapse`.
#
# WHAT IT BREAKS. The run ships a compile made for the one-pass search where today's compile owns the answer.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-sel1c and 2-tune: no FIRSTRUN line names the row.
SAB_ID="S5490-one-pass-goes-on-past-sel1-collapse"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run goes on past the ladder row `sel1-collapse`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5490."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ .name = "sel1-collapse", .deny = PCREC_NO_PREFILTER_COLLAPSE, .degrading = true,
      .applies = fit_sel1_collapse_applies, .act = FIT_SEL1_COLLAPSE,
      .on = FIT_L_OVERFLOW, .fof = FIT_FOF_OUT,
      .sets = { FIT_DD_SET, FIT_CR_TO_SEL1, FIT_SDR_KEEP, 0, FIT_CARRY_OVW, true, false,
                FIT_COMP_KEEP },
      .cells = { { ESEL_COLLAPSED_PREFILTER, ESEL_ROLE }, PFLW_SEL1, NULL },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS'
SAB_AFTER='{ .name = "sel1-collapse", .deny = PCREC_NO_PREFILTER_COLLAPSE, .degrading = true,
      .applies = fit_sel1_collapse_applies, .act = FIT_SEL1_COLLAPSE,
      .on = FIT_L_OVERFLOW, .fof = FIT_FOF_OUT,
      .sets = { FIT_DD_SET, FIT_CR_TO_SEL1, FIT_SDR_KEEP, 0, FIT_CARRY_OVW, true, false,
                FIT_COMP_KEEP },
      .cells = { { ESEL_COLLAPSED_PREFILTER, ESEL_ROLE }, PFLW_SEL1, NULL },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON /* SABOTAGE S5490 */'
