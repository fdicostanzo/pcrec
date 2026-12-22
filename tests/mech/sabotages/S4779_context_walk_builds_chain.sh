#!/usr/bin/env bash
# S4779 (lane earlyrefuse, 2026-12-21) -- the context-only possessify walks build the continuation chain nothing reads.
#
# WHAT IT BREAKS. K165's memory: a link per item per round of the fixpoint.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm's row "a ring of 1000 calls".
SAB_ID="S4779-context-walk-builds-chain"
SAB_FILE="src/opt/possessify.c"
SAB_SUITES="compilestack"
SAB_DESC='the context-only possessify walks build the continuation chain nothing reads'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4779."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (P->collect) return next;
'
SAB_AFTER='    /* SABOTAGE S4779 */
'
