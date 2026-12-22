#!/usr/bin/env bash
# S4966 (lane ledgerfix, 2026-12-22, K196) -- the arena of a declined island analysis is not given back.
#
# WHAT IT BREAKS. Every emitted copy of an alternation keeps its word list and trie, about 4 MB: 45 characters compile in 3 GB.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm, "a class alternation in three nested {41}".
SAB_ID="S4966-declined-island-analysis-kept"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="compilestack"
SAB_DESC='the arena of a declined island analysis is not given back'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4966."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!island) pcrec_arena_release_to(&v->cx->arena, blk, used);'
SAB_AFTER='    (void)blk, (void)used;   /* SABOTAGE S4966 */'
