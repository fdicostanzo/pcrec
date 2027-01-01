#!/usr/bin/env bash
# S6067 (K289, lane vmtwin; re-aimed by r450 F1) -- the third run, with the prefilter, is asked only where the DEFAULT
# artifact is a hybrid: a DFA artifact with groups, which was a hybrid before it was a DFA one, never runs the VM
# behind its prefilter again (ten blocks of the corpus).
SAB_ID='S6067-vm_rerun_no_hybrid'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='the third run, --engine=vm -fprefilter, happens only where the default artifact is a hybrid'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6067.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    vm_answer "vm hybrid vm" '
SAB_AFTER='    grep -q "^#define ${upx}_VM_PREFILTER *\"hybrid\"\$" "$1" && vm_answer "vm hybrid vm" '
