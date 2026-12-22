#!/usr/bin/env bash
# S4823 ([COVER-WALK-QUAD], lane quadwalk) -- the walk takes its rows as kept without testing that each one is a row of the next depth, so a plain literal's depths pile up and its second byte reads as a branch.
# Witness: facts `é{16}` and the literal covers (cover -> exact/machine-inexact).
SAB_ID='S4823-cover_rows_kept_unproved'
SAB_FILE='src/gen/known.c'
SAB_SUITES='kitproof'
SAB_DESC='kn_rows_kept answers yes for rows that left the frontier, so the cover walk compares rows of different depths and declines covers it must state'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4823.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (w->stamp[w->vbase[w->row[i].s] + w->row[i].c] != w->mark) return false;'
SAB_AFTER='        if (0 && w->stamp[w->vbase[w->row[i].s] + w->row[i].c] != w->mark) return false;   /* SABOTAGE S4823 */'
