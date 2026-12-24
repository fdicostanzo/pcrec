#!/usr/bin/env bash
# S5374 (lane bugset3, K248) -- the mark of an uneven line outlives the line.
SAB_ID='S5374-tab_unpads_later_lines'
SAB_FILE='src/gen/emit_code.c'
SAB_SUITES='code'
SAB_DESC='a tab or a non-ASCII byte takes the padding from the blocks of every later line'
SAB_REACH_POP='tests/code/run_code_tests.sh|^diag "a tab on an earlier line|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='at->bol = at->at + 1; at->uneven = false; }'
SAB_AFTER='at->bol = at->at + 1; }   /* SABOTAGE S5374 */'
