#!/usr/bin/env bash
# S5356 (lane bugset3, K255) -- a path is the sum of its spellings.
SAB_ID='S5356-library_path_adds_up'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='rxtsource'
SAB_DESC='the directory a line resolves in is always the spelled one, so a long chain of libraries passes the system path limit and a file that is there is refused'
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|^for kw in lib include|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (strlen(own) + strlen(ref) < sizeof ((pcrec_error *)0)->msg) return own;'
SAB_AFTER='    if (own) return own;   /* SABOTAGE S5356 */'
