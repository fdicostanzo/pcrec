#!/usr/bin/env bash
# S5810 (K265, lane k265) -- a nullable reference keeps its FIRST though a cut or a loop sets its group
SAB_ID='S5810-poss_ref_varies_ignored'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='a nullable reference keeps its FIRST though a cut or a loop sets its group'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5810. Witness: b+(k*+)\1 on bbk'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (f->acc.nullable && f->varies) goto widen;'
SAB_AFTER='    /* SABOTAGE S5810 */'
