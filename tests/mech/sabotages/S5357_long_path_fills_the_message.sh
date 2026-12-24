#!/usr/bin/env bash
# S5357 (lane bugset3, K255) -- a long path takes the whole message.
SAB_ID='S5357-long_path_fills_the_message'
SAB_FILE='shared/message_fit.c'
SAB_SUITES='core rxtsource'
SAB_DESC='no quoted text of a message gives way, so a long path leaves no room for what is wrong'
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|^lp_refuse "K255 a missing file|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (total(m, level, advice) >= cap)'
SAB_AFTER='    if (0)   /* SABOTAGE S5357 */'
