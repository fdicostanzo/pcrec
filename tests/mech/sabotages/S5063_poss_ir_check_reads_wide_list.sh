#!/usr/bin/env bash
# S5063 (lane stackfix, review r302 F5) -- --emit-ir's self-check compares a gate list that was given up at the limit, an internal error; tests/resource Section 1i
SAB_ID='S5063-poss_ir_check_reads_wide_list'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^possir=|1'
SAB_DESC='--emit-ir'"'"'s self-check compares a gate list that was given up at the limit, an internal error; tests/resource Section 1i'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5063.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (P->cx->want_ir && !ks->wide)'
SAB_AFTER='    if (P->cx->want_ir /* SABOTAGE S5063 */)'
