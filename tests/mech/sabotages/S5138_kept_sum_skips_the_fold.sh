#!/usr/bin/env bash
# S5138 (K216, review r308 F3) -- a reference that finds the FIRST of its name kept takes it without its own caseless fold.
SAB_ID='S5138-kept_sum_skips_the_fold'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/backrefs/shared_names.rxt'
SAB_DESC='a reference that finds the FIRST of its name kept takes it without its own caseless fold: a repeat before a caseless reference becomes possessive and matches are lost'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5138.'
SAB_REACH_POP='tests/backrefs/shared_names.rxt|^pattern .*[?]i:.*[?]i:|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (known) { f->acc = known->first; f->i = known->n; }
'
SAB_AFTER='        if (known) { f->acc = known->first; f->i = known->n; }
        if (known && f->i == f->a->u.bref.nrefs) { q->b_used = true; v = f->acc; goto done; }   /* SABOTAGE S5138 */
'
