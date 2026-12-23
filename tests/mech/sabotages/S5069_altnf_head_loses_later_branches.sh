#!/usr/bin/env bash
# S5069 (lane stackfix, review r303 FOLD-3) -- the head of an alternation whose branch count is no power of two loses its later groups, so a fold passes a branch it must not; altnf_rules.rxt `ba` on five branches
SAB_ID='S5069-altnf_head_loses_later_branches'
SAB_FILE='src/opt/altnf.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='the head of an alternation whose branch count is no power of two loses its later groups, so a fold passes a branch it must not; altnf_rules.rxt `ba` on five branches'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5069.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    while (top) acc = anf_head_join(r, acc, part[--top]);
'
SAB_AFTER='    /* SABOTAGE S5069 */
'
