#!/usr/bin/env bash
# S6064 (K289, lane vmtwin) -- a failure of the re-run is printed and not counted
SAB_ID='S6064-vm_rerun_failures_dropped'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='a failure of the re-run is printed and not counted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6064.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    total_pass=$pass0 total_pending=$pend0'
SAB_AFTER='    total_pass=$pass0 total_pending=$pend0 total_fail=0   # SABOTAGE S6064'
