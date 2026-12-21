#!/usr/bin/env bash
# S4756 (lane lmspine, 2026-12-21) -- each landmark candidate copies its prefix into a fresh A_CAT spine again (N^2/2 nodes).
#
# WHAT IT BREAKS. K150: compile memory quadratic in the number of candidates.
# Answers and emitted bytes are unchanged; only the compile's own cost sees it.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh's row
# "4000 class elements compile under a ... data cap" (refused out of memory).
SAB_ID="S4756-lmwalk-prefix-copied-per-candidate"
SAB_FILE="src/gen/lmwalk.c"
SAB_SUITES="compilestack"
SAB_DESC='each landmark candidate copies its prefix into a fresh A_CAT spine again (N^2/2 nodes)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4756."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (at >= 1) pcrec_cls_bits(st->cx, st->el[at], st->set);'
SAB_AFTER='    if (at >= 1) pcrec_cls_bits(st->cx, st->el[at], st->set);
    if (at >= 1) (void)pcrec_spine_build(st->cx, A_CAT, st->el, at);   /* SABOTAGE S4756 */'
