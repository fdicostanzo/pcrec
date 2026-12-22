#!/usr/bin/env bash
# S4826 ([COVER-WALK-QUAD], lane quadwalkfix, review r282 F5) -- once the rows are kept the walk stops reading eol views, so a row arriving later with a non-identity view goes unnoticed and `no-eol-view` reads `end-at-k`.
# Witness: facts `[ab\n]*a$\n` and `.*a$|.*b.*c`.
SAB_ID='S4826-cover_eol_view_unread_once_kept'
SAB_FILE='src/gen/known.c'
SAB_SUITES='kitproof'
SAB_DESC='kn_walk skips kn_eol_rows once the rows are kept, so the cover states a stretch across a row with an eol view'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4826.'
SAB_REACH='bash "$TREE/tests/kitproof/reach.sh" "$TREE" '"'"'-'"'"' '"'"'.*a$|.*b.*c'"'"' '"'"'--facts'"'"' --why'
SAB_REACH_EXPECT='REACH-FACTS-EQUAL
REACH-WHY=[no-eol-view]'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        kn_eol_rows(w);                      /* C9, the rows at k included */'
SAB_AFTER='        if (!w->kept) kn_eol_rows(w);        /* SABOTAGE S4826 */'
