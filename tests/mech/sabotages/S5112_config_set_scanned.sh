#!/usr/bin/env bash
# S5112 (K220) -- a config a target lists is searched for from the first row of the file.
SAB_ID='S5112-config_set_scanned'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='a config a target lists is searched for from the first row of the file: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5112.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^work_case cfgset|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!seen_add(seen, r)) return;   /* already materialised */
'
SAB_AFTER='    for (size_t i = 0; i < src->nrows && &src->rows[i] != r; i++) seen->probes++;   /* SABOTAGE S5112 */
    if (!seen_add(seen, r)) return;   /* already materialised */
'
