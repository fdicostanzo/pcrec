#!/usr/bin/env bash
# S6089 (K289, r450 F7) -- the matrix's corpus arm no longer asks for the VM re-run (a merge that takes the other
# side of that arm does exactly this): VM plants on patterns the DFA takes read UNDETECTED.
SAB_ID='S6089-vm_rerun_matrix_without'
SAB_FILE='tests/mech/run_sabotage_matrix.sh'
SAB_SUITES='vmrerun'
SAB_DESC='the sabotage matrix'"'"'s harness arm does not set RXTVM=1'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6089.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='PROCS="$INNER_PROCS" RXTVM=1 \'
SAB_AFTER='PROCS="$INNER_PROCS" \'
