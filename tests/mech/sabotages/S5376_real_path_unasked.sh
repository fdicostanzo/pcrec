#!/usr/bin/env bash
# S5376 (lane bugset3, K255) -- the real path is used where it does not lead to the directory.
SAB_ID='S5376-real_path_unasked'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='cli'
SAB_DESC='a line resolves from the real path of its directory although that path cannot be used, so a readable library is refused'
SAB_REACH_POP='tests/cli/run_cli_tests.sh|assert_eq "K255 |2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return there.is == KS_THERE ? real : dir;'
SAB_AFTER='    return real;   /* SABOTAGE S5376 */'
