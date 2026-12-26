# S5503 -- [caret U-A2] a one-pass run ends at the ladder rows `drop-compound` and `drop-end-mark`, which go on.
#
# WHAT IT BREAKS. A run that today's compile would have finished pays a second whole compile. Two plants of one class.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f): 2-compound and 2-endmark, a FIRSTRUN line where none is due.
SAB_ID="S5503-one-pass-ends-at-a-row-that-goes-on"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run ends at `drop-compound` and at `drop-end-mark`, rows that go on'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5503."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, 0, 0, false, false, FIT_COMP_OFF },
      .cells = FIT_CELLS_PASS, .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON,
'
SAB_AFTER='      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, 0, 0, false, false, FIT_COMP_OFF },
      .cells = FIT_CELLS_PASS, .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,   /* SABOTAGE S5503 */
'
SAB_FILE2="src/core/compile.c"
SAB_COUNT2=1
SAB_BEFORE2='      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON,
      .note = { "the match-end mark'
SAB_AFTER2='      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,   /* SABOTAGE S5503 */
      .note = { "the match-end mark'
