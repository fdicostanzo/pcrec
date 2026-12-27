#!/usr/bin/env bash
# S5812 (K265, lane k265) -- a cut INSIDE the group is not seen, only one around it
SAB_ID='S5812-poss_ref_cut_inside_unseen'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='a cut INSIDE the group is not seen, only one around it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5812. Witness: b+(k*+)\1 on bbk'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (under || (in & HOLDS_CUT)) F->varies[no] = true;'
SAB_AFTER='                if (under) F->varies[no] = true;   /* SABOTAGE S5812 */'
