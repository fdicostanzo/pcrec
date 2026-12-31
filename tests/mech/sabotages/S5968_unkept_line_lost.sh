# S5968 -- [K278, lane k278d] a line `says_add` has no memory to keep is dropped without a word.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 2b (tests/core/alloc_check.c, W10's compile that runs
# twice and W14: every call of a function of alloc_fallbacks.tsv is failed, whatever the sampling).
SAB_ID="S5968-unkept-line-lost"
SAB_FILE="src/core/compile.c"
SAB_SUITES="resource"
SAB_DESC='a warning there is no memory to keep is dropped instead of said at once'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5968."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        vfprintf(stderr, fmt, ap);'
SAB_AFTER='        /* SABOTAGE S5968: dropped */'
