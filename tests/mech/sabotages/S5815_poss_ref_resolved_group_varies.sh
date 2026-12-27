#!/usr/bin/env bash
# S5815 (K265, lane k265b) -- a second reference to a group already resolved does not learn that its text varies
SAB_ID='S5815-poss_ref_resolved_group_varies'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='a second reference to a group already resolved does not learn that its text varies'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5815. Witness: b+(k*+)\1|c\1 on bbk'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            f->varies = f->varies || F->varies[g];'
SAB_AFTER='            /* SABOTAGE S5815 */'
