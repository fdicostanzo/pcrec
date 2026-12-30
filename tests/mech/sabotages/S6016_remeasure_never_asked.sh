# S6016 -- [K285, review r432] the re-emission check is never asked.
#
# The opposite of S6010. WHERE IT IS SEEN: section (i) of tests/codegen/run_fallback_table.sh, the trace record of an
# ordinary ladder compile; no artifact and no diagnostic changes.
SAB_ID="S6016-remeasure-never-asked"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the re-emission check skips every entry of the ladder'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6016."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (st_fired != rs->fit_fired || !st_ok[i] || st_k[i] != st_final_k)'
SAB_AFTER='                if (true || st_fired != rs->fit_fired || !st_ok[i] || st_k[i] != st_final_k) /* SABOTAGE S6016 */'
