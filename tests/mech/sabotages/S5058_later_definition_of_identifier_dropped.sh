#!/usr/bin/env bash
# S5058 (K213) -- the second definition deriving an identifier is not chained.
SAB_ID='S5058-later_definition_of_identifier_dropped'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='the second definition deriving an identifier is not chained: the two-definitions refusal is gone and the first one wins silently; tests/resource Section 1f'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5058.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|one identifier, two definitions|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (first != i) defs->next_same[last[first]] = i;
'
SAB_AFTER='            if (first != i) (void)0;   /* SABOTAGE S5058 */
'
