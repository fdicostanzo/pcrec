#!/usr/bin/env bash
# S5372 (lane bugset3, K255) -- a linked library loses its refusal.
SAB_ID='S5372-linked_library_refusal_lost'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='rxtsource'
SAB_DESC='relink_lines stops at an include line it cannot resolve and does not say so, so a linked library with a missing or doubled include is accepted'
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|^lp_refuse "K255 a linked library.s |2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!r->name) { src->failed = true; return; }'
SAB_AFTER='        if (!r->name) return;   /* SABOTAGE S5372 */'
