# S5549 -- [caret U-A3] the driver does not note the forecast in front of the first NFA.
#
# WHAT IT BREAKS. A limit crossed in that build is not taken as a one-pass run's: `(?:^|x)a{0,65535}b`.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5549-forecast-not-noted"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the driver does not note the forecast in front of the first NFA'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5549."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            cx.one_pass_foreseen = cx.scan_bound.takes->present;
'
SAB_AFTER='            /* SABOTAGE S5549 */
'
