#!/usr/bin/env bash
# S5060 (lane stackfix, review r302 F2b) -- a link from position 255, the last one the automaton holds, is skipped, so a body of 256 positions counts as unambiguous
SAB_ID='S5060-poss_link_last_position_unread'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/possessify/k206.rxt'
SAB_REACH_POP='tests/possessify/k206.rxt|^pattern .*x{252}|1'
SAB_DESC='a link from position 255, the last one the automaton holds, is skipped, so a body of 256 positions counts as unambiguous'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5060.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (bs_empty(lasts)) return;'
SAB_AFTER='    if (bs_next(lasts, 0) >= 255) return;   /* SABOTAGE S5060 */'
