#!/usr/bin/env bash
# S5077 (K213) -- a config walked once is never walked again, however deep.
SAB_ID='S5077-config_memo_ignores_depth'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='the config memo forgets at which depth it was made: a chain declared base first nests past the limit and builds; tests/resource Section 1f'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5077.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|configs nested 65 deep, base first|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (clean[at_row] > depth) return 0;
'
SAB_AFTER='    if (clean[at_row]) return 0;   /* SABOTAGE S5077 */
'
