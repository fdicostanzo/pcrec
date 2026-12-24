# S5214 -- lane oom2, 2026-12-23. K226 (the class: something the arena does not own, held across an allocation on it): the parsed `analysis_source` is freed only when the copy succeeded.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5214
SAB_ID="S5214-source-stranded-on-nomem"
SAB_FILE="src/parse/rxt_find.c"
SAB_SUITES="resource"
SAB_DESC='a compile that runs out of memory while it copies a caller'"'"'s analysis text into its arena strands the parsed source'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5214."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_compile with an analysis text"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_rxt_source_free(owned);
    if (!ran) pcrec_arena_lose(&cx->arena, cx->arena.why, cx->arena.said);'
SAB_AFTER='    if (!ran) pcrec_arena_lose(&cx->arena, cx->arena.why, cx->arena.said);   /* SABOTAGE S5214 */
    pcrec_rxt_source_free(owned);'
