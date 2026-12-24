#!/usr/bin/env bash
# S5357 (lane bugset3, K255) -- a long path takes the whole message.
SAB_ID='S5357-long_path_fills_the_message'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='rxtsource'
SAB_DESC='rxt_fail prints the path whole, so a long one leaves no room for what is wrong'
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|^lp_refuse "K255 a missing file|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const PathCut c = path_cut(p->path, rest + cap / 4 < cap ? cap - 1 - rest : cap / 4);'
SAB_AFTER='    const PathCut c = path_cut(p->path, rest ? strlen(p->path) : 0);   /* SABOTAGE S5357 */'
