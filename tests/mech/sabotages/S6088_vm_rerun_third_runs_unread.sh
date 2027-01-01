#!/usr/bin/env bash
# S6088 (K289, r450 F2) -- the count of third runs is printed and read by nobody: all of them can go without a red.
SAB_ID='S6088-vm_rerun_third_runs_unread'
SAB_FILE='tests/size/run_size_log.sh'
SAB_SUITES='vmrerun'
SAB_DESC='run_size_log.sh does not compare the third runs with the blocks run again'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6088.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if [ "$vm_third" -ne "$vm_ran" ]; then'
SAB_AFTER='        if false; then   # SABOTAGE S6088'
