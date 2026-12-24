# S5255 -- lane oom2fix, 2026-12-23. review r318 F6: a fragment too large to read is reported against the entry file, line 0, and named nowhere.
# Witness: tests/core/cli_alloc_check.py, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5255
SAB_ID="S5255-fragment-nomem-names-entry"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="resource"
SAB_DESC='a fragment whose read runs out of memory is reported as the entry file'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5255."
SAB_REACH_POP='tests/core/cli_alloc_check.py|"a library and its fragment"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_arena_lose(&fr->arena, why, arena_strdup(&fr->arena, ferr.msg));'
SAB_AFTER='            pcrec_arena_lose(&fr->arena, why, NULL);   /* SABOTAGE S5255 */'
