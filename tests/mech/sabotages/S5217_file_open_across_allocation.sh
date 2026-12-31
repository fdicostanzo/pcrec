# S5217 -- lane oom2, 2026-12-23. K226: a FILE is open across an allocation that leaves by a jump; the driver counts open streams.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5217
SAB_ID="S5217-file-open-across-allocation"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:alloc"
SAB_DESC='the .rxt reader opens the file before it allocates the buffer, so a failed allocation leaves the stream open'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5217."
SAB_REACH_POP='tests/core/alloc_check.c|live_files\+\+|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    buf = pcrec_arena_alloc(p->arena, sz + 2);
    errno = 0;
    FILE *f = fopen(p->path, "rb");'
SAB_AFTER='    errno = 0;
    FILE *f = fopen(p->path, "rb");   /* SABOTAGE S5217 */
    buf = pcrec_arena_alloc(p->arena, sz + 2);'
