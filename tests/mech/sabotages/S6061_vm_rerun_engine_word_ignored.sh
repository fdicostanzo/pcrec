#!/usr/bin/env bash
# S6061 (K289, lane vmtwin) -- the re-run's artifact may be of any engine: a compiler that ignores --engine=vm runs the DFA twice and passes
SAB_ID='S6061-vm_rerun_engine_word_ignored'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='the re-run'"'"'s artifact may be of any engine: a compiler that ignores --engine=vm runs the DFA twice and passes'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6061.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if [ "$eng" != "$want" ]; then'
SAB_AFTER='    if false && [ "$eng" != "$want" ]; then   # SABOTAGE S6061'
