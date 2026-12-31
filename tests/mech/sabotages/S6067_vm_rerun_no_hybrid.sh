#!/usr/bin/env bash
# S6067 (K289, lane vmtwin) -- a hybrid's block is run again without its prefilter only: what the VM does with the
# prefilter's answer (S140) goes unseen.
SAB_ID='S6067-vm_rerun_no_hybrid'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='the third run, --engine=vm -fprefilter on a hybrid artifact, never happens'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6067.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        vm_answer "vm hybrid vm" '
SAB_AFTER='        false && vm_answer "vm hybrid vm" '
