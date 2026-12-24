# S5262 -- lane oom2fix, 2026-12-23. review r318 F5a, K226 class: a caller's analysis text whose parse ran out of memory refuses the attempt, so the unroll ladder drops that factor and ships another.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5262
SAB_ID="S5262-analysis-text-nomem-is-a-refusal"
SAB_FILE="src/parse/rxt_find.c"
SAB_SUITES="resource"
SAB_DESC='an analysis text that could not be parsed for want of memory is a refusal of the attempt, not of the compile'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5262."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_compile, an analysis text in the unroll ladder"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (why) pcrec_arena_lose(&cx->arena, why, ferr.msg);'
SAB_AFTER='        (void)why;   /* SABOTAGE S5262 */'
