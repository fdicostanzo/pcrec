#!/usr/bin/env bash
# S6063 (K289, lane vmtwin) -- every give-up of the forced VM passes, not only the documented ones
SAB_ID='S6063-vm_rerun_any_giveup_passes'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='every give-up of the forced VM passes, not only the documented ones'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6063.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if [ -n "$vm_tag" ] && bash "$ROOT_DIR/tests/axes/engine_vm_named.sh" giveup "$cur_file:$line"; then'
SAB_AFTER='            if [ -n "$vm_tag" ]; then   # SABOTAGE S6063'
