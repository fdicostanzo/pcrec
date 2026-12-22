#!/usr/bin/env bash
# S4824 ([COVER-WALK-QUAD], lane quadwalk) -- once the rows are kept, a depth's new rows are compared among themselves only, never with the old rows' set, so a branch between an old and a new row is missed.
# Witness: facts `[ab]*a[ab]*a[ab]*c`: exact/machine-inexact|- becomes end-at-k|3 (at depth 2 the old rows allow [ab], the new one [abc]).
SAB_ID='S4824-cover_new_row_not_compared'
SAB_FILE='src/gen/known.c'
SAB_SUITES='kitproof'
SAB_DESC='the kept walk takes its first NEW row as the depth'"'"'s reference set instead of the old rows'"'"' agreed set, so an old/new branch reads as an exact depth'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4824.'
SAB_REACH='bash "$TREE/tests/kitproof/reach.sh" "$TREE" '"'"'-'"'"' '"'"'[ab]*a[ab]*a[ab]*c'"'"' '"'"'--facts'"'"' --why'
SAB_REACH_EXPECT='REACH-FACTS-EQUAL
REACH-WHY=[exact/machine-inexact]'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (i == 0) memcpy(first, b32, 32);'
SAB_AFTER='            if (i == w->fresh) memcpy(first, b32, 32);   /* SABOTAGE S4824 */'
