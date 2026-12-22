#!/usr/bin/env bash
# S5030 (K205, lane smallfix) -- the callout witness's smallest-member search walks the other class from its first interval again.
SAB_ID='S5030-callout_min_search_is_a_scan'
SAB_FILE='src/opt/callout.c'
SAB_SUITES='resource'
SAB_DESC='co_char_min scans the other class from its start per lookup instead of searching it: same refusal, quadratic in the class sizes; tests/resource Section 1f counts the comin steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5030.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|walkwork_case comin |1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        int j = co_first(b, alo, &k->min_n, &k->min_steps);'
SAB_AFTER='        int j = 0;   /* SABOTAGE S5030 */
        k->min_n++;
        while (j < b->n && b->iv[j].hi < alo) { j++; k->min_steps++; }'
