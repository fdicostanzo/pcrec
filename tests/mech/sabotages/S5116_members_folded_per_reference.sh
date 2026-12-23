#!/usr/bin/env bash
# S5116 (K216) -- the FIRST of a name is added up again from all its groups at every reference to it.
SAB_ID='S5116-members_folded_per_reference'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_DESC='the FIRST of a name is added up again from all its groups at every reference to it: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5116.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case possess .N references to a name|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (known) { f->acc = *known; f->i = f->a->u.bref.nrefs; }
'
SAB_AFTER='        (void)known;   /* SABOTAGE S5116 */
'
