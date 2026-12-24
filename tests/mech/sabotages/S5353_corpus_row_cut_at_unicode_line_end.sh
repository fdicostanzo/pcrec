#!/usr/bin/env bash
# S5353 (lane bugset3, K257) -- the shared corpus reader cuts a row at U+0085 or U+2028, so a pattern holding one is lost.
SAB_ID='S5353-corpus_row_cut_at_unicode_line_end'
SAB_FILE='scripts/emit_sweep.py'
SAB_SUITES='emitsweep'
SAB_DESC='list_source_rows splits with str.splitlines(), which also ends a line at U+0085 and U+2028; the pattern is cut there and its row no longer fits the header'
SAB_REACH_POP='scripts/tests/emit_sweep.py.test|U\+2028 is read whole|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for line in out.decode("utf-8", errors="surrogateescape").split("\n"):'
SAB_AFTER='    for line in out.decode("utf-8", errors="surrogateescape").splitlines():   # SABOTAGE S5353'
