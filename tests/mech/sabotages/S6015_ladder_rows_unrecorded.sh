# S6015 -- [K285, review r432] the ladder does not record which rows its figures were measured under.
#
# The re-emission check then goes silent wherever a row fired before the ladder. WHERE IT IS SEEN: section (i) of
# tests/codegen/run_fallback_table.sh, the trace record of witness a.
SAB_ID="S6015-ladder-rows-unrecorded"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the ladder does not record the rows its figures were measured under, so the check skips every compile a row preceded'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6015."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            st_fired = rs->fit_fired;'
SAB_AFTER='            /* SABOTAGE S6015 */'
