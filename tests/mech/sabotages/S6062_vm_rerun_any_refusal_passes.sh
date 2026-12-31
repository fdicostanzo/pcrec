#!/usr/bin/env bash
# S6062 (K289, lane vmtwin) -- any refusal of --engine=vm counts as a documented one, so the re-run's population can fall to 0 unseen
SAB_ID='S6062-vm_rerun_any_refusal_passes'
SAB_FILE='tests/harness/run.sh'
SAB_SUITES='vmrerun'
SAB_DESC='any refusal of --engine=vm counts as a documented one, so the re-run'"'"'s population can fall to 0 unseen'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6062.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if [ -n "$ln" ] && [[ "$err" == *"$ln"* ]]; then'
SAB_AFTER='            if [ -n "$ln" ]; then   # SABOTAGE S6062'
