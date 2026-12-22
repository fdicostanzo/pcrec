#!/usr/bin/env bash
# S4972 (lane possquad) -- an ambiguous loop marks every loop walked after it as ambiguous, not only the ones around it: a verdict is lost, no answer moves; run_possessify_tests.sh section 12 reads the stamp.
SAB_ID='S4972-poss_ambiguity_leaks_to_sibling'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='possdiff'
SAB_DESC='an ambiguous loop marks every loop walked after it as ambiguous, not only the ones around it: a verdict is lost, no answer moves; run_possessify_tests.sh section 12 reads the stamp'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4972.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    P->hard = false;
    pss_walk(P, a->l, eff'
SAB_AFTER='    /* SABOTAGE S4972 */
    pss_walk(P, a->l, eff'
