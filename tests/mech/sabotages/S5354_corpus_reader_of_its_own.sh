#!/usr/bin/env bash
# S5354 (lane bugset3, K257) -- a corpus reader that goes on past a file it cannot list.
SAB_ID='S5354-corpus_reader_of_its_own'
SAB_FILE='tests/startset/startset_lib.py'
SAB_SUITES='emitsweep'
SAB_DESC='startset_lib.corpus_blocks takes the end of the walk at an unlistable file for the end of the corpus: the blocks from there on leave the population without a word'
SAB_REACH_POP='scripts/tests/emit_sweep.py.test|^reader startset_lib|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for rel, row in emit_sweep.corpus_rows(pcrec, tree, 120):'
SAB_AFTER='    def until_unlistable():   # SABOTAGE S5354
        try:
            yield from emit_sweep.corpus_rows(pcrec, tree, 120)
        except SystemExit:
            return
    for rel, row in until_unlistable():'
