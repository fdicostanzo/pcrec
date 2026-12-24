# S5280 -- lane notknown, 2026-12-23. K234: the refusal is right and its reason is not: a process at its descriptor limit is told it is out of memory.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5280
SAB_ID="S5280-every-cause-is-memory"
SAB_FILE="src/core/ksrc.c"
SAB_SUITES="resource"
SAB_DESC='a file that could not be read is refused as out of memory whatever the cause'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5280."
SAB_REACH_POP='tests/core/alloc_check.c|"an analysis file that shadows a built-in one", w10_compile_shadow|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return why == ENOMEM ? "out of memory" : strerror(why);'
SAB_AFTER='    return why ? "out of memory" : strerror(why);   /* SABOTAGE S5280 */'
