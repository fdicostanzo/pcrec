# S5327 — K250: AN ALLOCATION IS MADE BESIDE THE ALLOCATOR (analyze/main.c),
# one whose failure nobody asks about.
#
# Detector: tests/core/alloc_calls_check.py (run by run_core_tests.sh).
SAB_ID="S5327-analyzer-bare-malloc"
SAB_FILE="analyze/main.c"
SAB_SUITES="core"
SAB_DESC="pcrec-analyze calls malloc itself, outside the allocator that ends the run on a failure (K250)"
SAB_DOC_FIGURE="core red on alloc_calls_check. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5327."
SAB_REACH_POP='tests/core/run_core_tests.sh|alloc_calls_check\.py" "\$ROOT_DIR"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    char **pos = xmalloc((size_t)argc + 1, sizeof(char *));'
SAB_AFTER='    char **pos = malloc(((size_t)argc + 1) * sizeof(char *));   /* SABOTAGE S5327 */'
