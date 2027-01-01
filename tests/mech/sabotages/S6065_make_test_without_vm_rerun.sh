#!/usr/bin/env bash
# S6065 (K289, lane vmtwin) -- make test-corpus no longer asks for the VM re-run
SAB_ID='S6065-make_test_without_vm_rerun'
SAB_FILE='Makefile'
SAB_SUITES='vmrerun'
SAB_DESC='make test-corpus no longer asks for the VM re-run'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6065.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='@set +e; RXTVM=1 PROCS='
SAB_AFTER='@set +e; PROCS='
