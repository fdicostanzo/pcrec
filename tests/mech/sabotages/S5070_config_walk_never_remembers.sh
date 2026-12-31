#!/usr/bin/env bash
# S5070 (lane stackfix, K213; review r306) -- a config reached a second time by `from` is walked again, 2 to the 40 walks for the witness; tests/resource group possess, cfgfrom
SAB_ID='S5070-config_walk_never_remembers'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:possess,walk"
SAB_REACH_POP='tests/resource/run_resource_tests.sh|cfgfrom: .cfgs walks over 41 configs|1'
SAB_DESC='a config reached a second time by `from` is walked again, 2 to the 40 walks for the witness; tests/resource group possess, cfgfrom'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5070.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (clean[at_row] > depth) return 0;
'
SAB_AFTER='    /* SABOTAGE S5070 */
'
