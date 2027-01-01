#!/usr/bin/env bash
# S6060 (K289, lane vmtwin) -- the VM re-run is never called: run.sh runs every DFA block once, as before K289
SAB_ID='S6060-vm_rerun_skipped'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='the VM re-run is never called: run.sh runs every DFA block once, as before K289'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6060.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    vm_rerun "$bdir/gen.c" rx'
SAB_AFTER='    : vm_rerun "$bdir/gen.c" rx   # SABOTAGE S6060'
