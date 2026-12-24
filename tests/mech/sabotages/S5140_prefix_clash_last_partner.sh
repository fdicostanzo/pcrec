#!/usr/bin/env bash
# S5140 (K220) -- a later target of the same prefix replaces the partner named in a prefix clash.
SAB_ID='S5140-prefix_clash_last_partner'
SAB_FILE='cli/main.c'
SAB_SUITES='resource'
SAB_DESC='a later target of the same prefix replaces the partner named in a prefix clash: the third file is named, not the second; tests/resource asks for the pair'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5140.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|CLASHD/c2.rxt|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        else if (i < c->ci && strcmp(c->all[i].owner, c->all[j].owner)) { c->ci = i; c->cj = j; }
'
SAB_AFTER='        else if (i <= c->ci && strcmp(c->all[i].owner, c->all[j].owner)) { c->ci = i; c->cj = j; }   /* SABOTAGE S5140 */
'
