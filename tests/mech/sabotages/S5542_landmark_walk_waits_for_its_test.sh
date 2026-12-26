# S5542 -- [caret U-A3] on the landmark walk the test for the needed byte does not stay in front, though the scan-choice cell `front` is on.
#
# WHAT IT BREAKS. The walk looks for landmarks and pays for the test later: `(?:^|x)q[^;]*;`.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, WORK.
SAB_ID="S5542-landmark-walk-waits-for-its-test"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='on the landmark walk the test for the needed byte does not stay in front, though the scan-choice cell `front` is on'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5542."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (precheck && scan_keeps_front(cx)) {'
SAB_AFTER='/* SABOTAGE S5542 */     if (0 && precheck && scan_keeps_front(cx)) {'
