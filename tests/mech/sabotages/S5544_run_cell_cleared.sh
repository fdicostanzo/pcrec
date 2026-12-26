# S5544 -- [caret U-A3] a needed run does not keep its test: the scan-choice cell `run` is off.
#
# WHAT IT BREAKS. `(?:^|,)a.*zz` takes the landmark walk, which looks for one `z`.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES, WORK.
SAB_ID="S5544-run-cell-cleared"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a needed run does not keep its test: the scan-choice cell `run` is off'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5544."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.present = true, .front = true, .run = true,'
SAB_AFTER='/* SABOTAGE S5544 */ .present = true, .front = true, .run = false,'
