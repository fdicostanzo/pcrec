# S5211 -- lane oom2, 2026-12-23. K226: the landing `pcrec_arena_run` sets is never taken, so an arena no compile owns aborts the process.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5211
SAB_ID="S5211-landing-ignored"
SAB_FILE="src/core/arena.c"
SAB_SUITES="resource"
SAB_DESC='a failed allocation on an arena no compile owns aborts the process again (K226 re-opened): the landing is never taken'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5211."
SAB_REACH_POP='tests/core/alloc_check.c|w10_sweep\(&w10_rows|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (a->land) longjmp(a->land->jb, 1);'
SAB_AFTER='    if (0) longjmp(a->land->jb, 1);   /* SABOTAGE S5211 */'
