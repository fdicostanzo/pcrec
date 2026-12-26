# S5550 -- [caret U-A3] a pattern whose machine matches only at offset 0 keeps the one-pass search.
#
# WHAT IT BREAKS. `^abc|(?!)x` goes from one attempt to a scan (r383 F2).
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5550-one-attempt-becomes-a-scan"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a pattern whose machine matches only at offset 0 keeps the one-pass search'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5550."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (scan->present &&
'
SAB_AFTER='                if (0 && scan->present &&   /* SABOTAGE S5550 */
'
