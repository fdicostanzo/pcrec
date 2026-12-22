#!/usr/bin/env bash
# S4909 (lane ledgerbuild, 2026-12-22, K196) -- the declared capacities are not published before an attempt can stop.
#
# WHAT IT BREAKS. A smaller unroll factor ships an artifact that reaches less depth than the default declares.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "a stopped default's capacity is the floor", K=2.
SAB_ID="S4909-capacity-of-a-stopped-attempt-lost"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="sizeterm"
SAB_DESC='the declared capacities are not published before an attempt can stop'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4909."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    job->vm_frame_capacity  = pl->caps.bt_frames;'
SAB_AFTER='    job->vm_frame_capacity  = node_floor > PCREC_MAX_VM_NODES ? 1 : pl->caps.bt_frames;   /* SABOTAGE S4909 */'
