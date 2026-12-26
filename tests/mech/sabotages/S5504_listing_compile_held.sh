# S5504 -- [caret U-A2] a compile with a listing beside it may hold its artifact.
#
# WHAT IT BREAKS. A listing is appended once; a held first run and the second run both write it.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-listing.
SAB_ID="S5504-listing-compile-held"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a compile with a listing beside it may hold an artifact that lost its match-here machine'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5504."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.may_hold = out && !ir_out && !facts_hook &&
'
SAB_AFTER='.may_hold = out &&   /* SABOTAGE S5504 */
'
