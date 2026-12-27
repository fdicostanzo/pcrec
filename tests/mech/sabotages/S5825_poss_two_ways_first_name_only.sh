#!/usr/bin/env bash
# S5825 (K266, lane k266) -- a reference by a name two groups have reads only the first of them
# Re-aimed (lane k266c, r404 F1): the pass reads the one marked set, so the clause is that
# walk's. S104 is the same line judged by what a reference resolves to; this row, by a loop's verdict.
SAB_ID='S5825-poss_two_ways_first_name_only'
SAB_FILE='src/opt/atomic.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/twoways.rxt'
SAB_DESC='a reference by a name two groups have reads only the first of them'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5825. Witness: (?J)(?<n>k)?(?:(?:|(?<n>))b){2}\k<n> on bb'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (int i = 0; i < a->u.bref.nrefs; i++)
            if (a->u.bref.refs[i] > 0 && a->u.bref.refs[i] < nmark) mark[a->u.bref.refs[i]] = true;'
SAB_AFTER='        for (int i = 0; i < 1 && i < a->u.bref.nrefs; i++)   /* SABOTAGE S5825 */
            if (a->u.bref.refs[i] > 0 && a->u.bref.refs[i] < nmark) mark[a->u.bref.refs[i]] = true;'
