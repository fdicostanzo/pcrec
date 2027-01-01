#!/usr/bin/env bash
# S5139 (K220) -- the prefix clash reported is the last one seen, not the earliest target of the invocation.
SAB_ID='S5139-prefix_clash_last_seen'
SAB_FILE='cli/main.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:possess"
SAB_DESC='the prefix clash reported is the last one seen, not the earliest target of the invocation: another pair of files is named; tests/resource asks for the pair'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5139.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|CLASHD/c2.rxt|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        else if (i < c->ci && strcmp(c->all[i].owner, c->all[j].owner)) { c->ci = i; c->cj = j; }
'
SAB_AFTER='        else if (strcmp(c->all[i].owner, c->all[j].owner)) { c->ci = i; c->cj = j; }   /* SABOTAGE S5139 */
'
