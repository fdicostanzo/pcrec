# S5492 -- [caret U-A2] a one-pass run goes on past the ladder row `prefilter-collapse`.
#
# WHAT IT BREAKS. The run ships a compile made for the one-pass search where today's compile owns the answer.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-pfc: no FIRSTRUN line names the row.
SAB_ID="S5492-one-pass-goes-on-past-prefilter-collapse"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run goes on past the ladder row `prefilter-collapse`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5492."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ .name = "prefilter-collapse", .deny = PCREC_NO_PREFILTER_COLLAPSE, .degrading = true,
      .fof = FIT_FOF_IN, .applies = fit_collapse_applies, .act = FIT_COLLAPSE, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_TO_SIZECAP, FIT_SDR_KEEP, 0, FIT_CARRY_SIZECAP, false, true,
                FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_PASS }, PFLW_SIZECAP, NULL },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS'
SAB_AFTER='{ .name = "prefilter-collapse", .deny = PCREC_NO_PREFILTER_COLLAPSE, .degrading = true,
      .fof = FIT_FOF_IN, .applies = fit_collapse_applies, .act = FIT_COLLAPSE, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_TO_SIZECAP, FIT_SDR_KEEP, 0, FIT_CARRY_SIZECAP, false, true,
                FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_PASS }, PFLW_SIZECAP, NULL },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON /* SABOTAGE S5492 */'
