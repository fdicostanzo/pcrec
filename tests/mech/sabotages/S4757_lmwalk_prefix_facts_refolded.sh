#!/usr/bin/env bash
# S4757 (lane lmspine, 2026-12-21) -- the prefix facts are refolded from the first element for every candidate.
#
# WHAT IT BREAKS. K150's second half: every candidate lowers its whole prefix again, so the lowering's arena scratch is quadratic even with no spine copied.
# Answers and emitted bytes are unchanged; only the compile's own cost sees it.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh's row
# "4000 class elements compile under a ... data cap" (refused out of memory).
SAB_ID="S4757-lmwalk-prefix-facts-refolded"
SAB_FILE="src/gen/lmwalk.c"
SAB_SUITES="compilestack"
SAB_DESC='the prefix facts are refolded from the first element for every candidate'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4757."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    Nfa *nfa = &st->cx->job->lmnfa;
'
SAB_AFTER='    Nfa *nfa = &st->cx->job->lmnfa;
    st->folded = 0;   /* SABOTAGE S4757 */
'
