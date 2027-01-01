#!/usr/bin/env bash
# S6086 (K289, r450 F4) -- a count above its band is green: the floor keeps falling behind the corpus and hides as
# many blocks as it grew.
SAB_ID='S6086-vm_rerun_no_band'
SAB_FILE='tests/size/run_size_log.sh'
SAB_SUITES='vmrerun'
SAB_DESC='run_size_log.sh does not ask for a floor to be raised when a count is above its band'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6086.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    elif [ "$1" -gt "$(($2 + vm_band))" ]; then'
SAB_AFTER='    elif false; then   # SABOTAGE S6086'
