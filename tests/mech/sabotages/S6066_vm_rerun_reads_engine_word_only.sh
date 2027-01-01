#!/usr/bin/env bash
# S6066 (K289, lane vmtwin) -- a VM artifact whose search the DFA runs (RX_VM_SEARCH "dfa") counts as run on the VM: the
# patterns K289 lost are lost again. The size log cannot see it (its engine column says vm): the check's own witness does.
SAB_ID='S6066-vm_rerun_reads_engine_word_only'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='the re-run reads the engine word alone, so a VM artifact whose search the DFA runs is never run on the VM'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6066.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        ("vm vm")       vm_already='
SAB_AFTER='        ("vm "*)        vm_already='
