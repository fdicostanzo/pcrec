#!/usr/bin/env bash
# S5131 (K219) -- a target taken out of the walk and put in again keeps the end of its old stretch, so a caller goes on from a stretch that is not what the target reaches; patterns are refused by an internal error (k219.rxt, and run_recursion_diff.sh section 6).
SAB_ID='S5131-stale_stretch_kept'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness recursion'
SAB_HARNESS_TARGET='tests/recursion'
SAB_DESC='a target taken out of the walk and put in again keeps the end of its old stretch, so a caller goes on from a stretch that is not what the target reaches; patterns are refused by an internal error (k219.rxt, and run_recursion_diff.sh section 6)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5131.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    v->reach_end[r].n = 0;
'
SAB_AFTER='    /* SABOTAGE S5131: the old end stays */
'
