#!/usr/bin/env bash
# S5358 (lane bugset3, K255) -- a linked library is parsed twice.
SAB_ID='S5358-linked_library_read_again'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='rxtsource'
SAB_DESC='a library reached by a link from another directory is opened and parsed again, so its names and its lib lines can come from different bytes'
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|grep -c "\^WALKWORK.relink|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='closure_first(cl, rreal),
'
SAB_AFTER='NULL,   /* SABOTAGE S5358 */
'
