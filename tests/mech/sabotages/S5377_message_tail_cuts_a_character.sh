#!/usr/bin/env bash
# S5377 (lane bugset3, K255) -- a cut text can begin inside a character.
SAB_ID='S5377-message_tail_cuts_a_character'
SAB_FILE='shared/message_fit.c'
SAB_SUITES='core rxtsource'
SAB_DESC='the kept end of a long text begins inside a UTF-8 character'
SAB_REACH_POP='tests/core/message_fit_check.c|row\("no character is cut"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int i = 0; i < 3 && tail < n && inside(s[tail]); i++) tail++;'
SAB_AFTER='    /* SABOTAGE S5377 */'
