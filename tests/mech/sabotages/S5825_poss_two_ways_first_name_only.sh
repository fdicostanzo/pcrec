#!/usr/bin/env bash
# S5825 (K266, lane k266) -- a reference by a name two groups have reads only the first of them
SAB_ID='S5825-poss_two_ways_first_name_only'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='refempty'
SAB_DESC='a reference by a name two groups have reads only the first of them'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5825. Witness: (?J)(?:(?:(?<n>c)|(?<n>)|)b){2}\k<n>c'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int i = 0; i < a->u.bref.nrefs; i++) {
        const int g = a->u.bref.refs[i];
        if (g >= 1 && g <= t->ncap)'
SAB_AFTER='    for (int i = 0; i < 1; i++) {   /* SABOTAGE S5825 */
        const int g = a->u.bref.refs[i];
        if (g >= 1 && g <= t->ncap)'
