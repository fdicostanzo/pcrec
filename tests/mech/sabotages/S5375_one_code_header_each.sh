#!/usr/bin/env bash
# S5375 (lane bugset3, K248) -- a definition's second code-header is lost.
SAB_ID='S5375-one_code_header_each'
SAB_FILE='src/gen/emit_code.c'
SAB_SUITES='code'
SAB_DESC='only the first code-header line of a reached definition is written'
SAB_REACH_POP='tests/code/run_code_tests.sh|^diag "a definition.s second header|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='h < segs[s].node->u.callout->nheaders; h++)'
SAB_AFTER='h < segs[s].node->u.callout->nheaders && h < 1; h++)   /* SABOTAGE S5375 */'
