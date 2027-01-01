#!/usr/bin/env bash
# S6063 (K289, lane vmtwin) -- a DFA artifact with groups counts as a plain one and is not run on the VM.
SAB_ID='S6063-vm_rerun_dfa_with_groups_plain'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='a DFA artifact with groups is not run again: a default that makes one of a VM artifact takes its VM test away'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6063.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if ! grep -qE '"'"'^#define [A-Z0-9_]*_NCAPS '
SAB_AFTER='            if true || ! grep -qE '"'"'^#define [A-Z0-9_]*_NCAPS '
