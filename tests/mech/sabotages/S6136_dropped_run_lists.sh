# S6136 -- [K293, lane walkmend] a run whose artifact gives way to the held one forces its facts and writes its listing too.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 2b (tests/core/alloc_check.c, W10's compile that runs
# twice: the last calls are all trials). An allocation that fails in that listing is lost with it, and nothing says so.
SAB_ID="S6136-dropped-run-lists"
SAB_FILE="src/core/compile.c"
SAB_SUITES="resource"
SAB_DESC='a compile answers whole although an allocation failed, in the listing of an artifact that was dropped'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6136."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const bool lists = facts_hook && !(this_run->held && pcrec_dec_is_str(&cx, "DFA_MATCH", "search-filter"));'
SAB_AFTER='        const bool lists = facts_hook;   /* SABOTAGE S6136 */'
