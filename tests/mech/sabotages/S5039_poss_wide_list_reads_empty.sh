#!/usr/bin/env bash
# S5039 (lane possquadfix, review r299) -- past PCREC_MAX_POSS_GATES the dropped gate list reads as no gate at all, so a loop is possessive that must keep its backtracking; tests/resource Section 1i reads the stamp (F6).
SAB_ID='S5039-poss_wide_list_reads_empty'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:possess"
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^posslimit_case .* 4097 0x0|2'
SAB_DESC='past PCREC_MAX_POSS_GATES the dropped gate list reads as no gate at all, so a loop is possessive that must keep its backtracking; tests/resource Section 1i reads the stamp (F6)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5039.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (sm->wide) bs_all(acc.f);'
SAB_AFTER='    /* SABOTAGE S5039 */'
