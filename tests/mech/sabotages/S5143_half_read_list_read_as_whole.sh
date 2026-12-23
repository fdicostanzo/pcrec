#!/usr/bin/env bash
# S5143 (K216, review r308 F3) -- a reference that finds part of its name added up takes that part for the whole.
SAB_ID='S5143-half_read_list_read_as_whole'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/backrefs/shared_names.rxt'
SAB_DESC='a reference that finds part of its name added up takes that part for the whole: a repeat before it becomes possessive and matches are lost'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5143.'
SAB_REACH_POP='tests/backrefs/shared_names.rxt|Found by the search, wrong when a half-read list|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (known) { f->acc = known->first; f->i = known->n; }
'
SAB_AFTER='        if (known) { f->acc = known->first; f->i = f->a->u.bref.nrefs; }   /* SABOTAGE S5143 */
'
