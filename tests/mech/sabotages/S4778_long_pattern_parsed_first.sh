#!/usr/bin/env bash
# S4778 (lane earlyrefuse, 2026-12-21) -- a pattern longer than the emitted-code limit is parsed and compiled before it is refused.
#
# WHAT IT BREAKS. K154's memory: some 700 bytes per pattern byte before a refusal that was certain.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm's row "a 1000000-way alternation".
SAB_ID="S4778-long-pattern-parsed-first"
SAB_FILE="src/core/compile.c"
SAB_SUITES="compilestack"
SAB_DESC='a pattern longer than the emitted-code limit is parsed and compiled before it is refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4778."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!describe_ncap) refuse_long_text(&cx);'
SAB_AFTER='        if (0 && !describe_ncap) refuse_long_text(&cx);   /* SABOTAGE S4778 */'
