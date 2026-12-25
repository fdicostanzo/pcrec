#!/usr/bin/env bash
# S5373 (lane bugset3, K255) -- a linked library has no digest.
SAB_ID='S5373-linked_library_without_digest'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='rxtsource'
SAB_DESC='a library reached by a link has no digest, so the right pin on its line is refused'
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|K255 the right pin on a link to a library already read|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    memcpy(src->sha256, first->sha256, sizeof src->sha256);'
SAB_AFTER='    /* SABOTAGE S5373 */'
