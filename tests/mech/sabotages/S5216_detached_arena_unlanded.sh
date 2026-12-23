# S5216 -- lane oom2, 2026-12-23. K226: an arena no compile owns is allocated from with no landing.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5216
SAB_ID="S5216-detached-arena-unlanded"
SAB_FILE="src/core/compile.c"
SAB_SUITES="resource"
SAB_DESC='the template compile allocates from its own arena outside pcrec_arena_run, so any failure there aborts; alloc_check.c fails the allocation itself, before any is made to fail'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5216."
SAB_REACH_POP='tests/core/alloc_check.c|a->cx && !a->land|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const bool ran = pcrec_arena_run(&j.a, subst_body, &j);'
SAB_AFTER='    const bool ran = true; subst_body(&j);   /* SABOTAGE S5216 */'
