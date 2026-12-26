# S5553 -- [caret U-A3] a compound's parts that were thrown away still say their warnings.
#
# WHAT IT BREAKS. `(?:^|\s)\p{L}+\d` in utf8 warns of parts that do not ship, and more than once.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, MESSAGES.
SAB_ID="S5553-dropped-parts-still-speak"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a compound'\''s parts that were thrown away still say their warnings'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5553."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!pcrec_scan_moved(cx)) return;
    free(*cx->says);'
SAB_AFTER='    if (cx) return;   /* SABOTAGE S5553 */
    free(*cx->says);'
