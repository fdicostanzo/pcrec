# S5545 -- [caret U-A3] the test for the needed byte does not stay in front of the search: the scan-choice cell `front` is off.
#
# WHAT IT BREAKS. `(?:^|,)[^,;]*;` walks a text without a `;`.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, WORK.
SAB_ID="S5545-front-cell-cleared"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the test for the needed byte does not stay in front of the search: the scan-choice cell `front` is off'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5545."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.present = true, .front = true, .run = true,'
SAB_AFTER='/* SABOTAGE S5545 */ .present = true, .front = false, .run = true,'
