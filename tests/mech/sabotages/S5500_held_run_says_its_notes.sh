# S5500 -- [caret U-A2] a run whose artifact is held says its drop notes.
#
# WHAT IT BREAKS. The compile says each note twice, once of an artifact that may not ship.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-heldrow.
SAB_ID="S5500-held-run-says-its-notes"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a run whose artifact is held says its drop notes'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5500."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        char *held_says = run.says;
        PcrecListing held_listing = run.listing;
        run.says = NULL;'
SAB_AFTER='        char *held_says = NULL;   /* SABOTAGE S5500 */
        PcrecListing held_listing = run.listing;'
