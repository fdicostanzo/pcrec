#!/usr/bin/env bash
# S6062 (K289, lane vmtwin) -- the floor of blocks the VM answers is not asked: the next default that moves patterns
# off the VM, in a way vm_rerun does not see, is silent again.
SAB_ID='S6062-vm_rerun_no_floor'
SAB_FILE='tests/size/run_size_log.sh'
SAB_SUITES='vmrerun'
SAB_DESC='run_size_log.sh does not compare the blocks the VM answered with their floor'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6062.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    elif [ "$((vm_ran + vm_on))" -lt "$vm_floor" ]; then'
SAB_AFTER='    elif false; then   # SABOTAGE S6062'
