#!/usr/bin/env bash
# S5040 (lane possquadfix, review r299) -- joining two gate lists reads the kept one again for every gate added to it, so an alternation of n gates costs n squared; tests/resource Section 1i counts it (F2).
SAB_ID='S5040-poss_gate_list_marked_per_join'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:possess"
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^read -r pgn. pgs. .*possgates 4(096|200)|2'
SAB_DESC='joining two gate lists reads the kept one again for every gate added to it, so an alternation of n gates costs n squared; tests/resource Section 1i counts it (F2)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5040.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (P->marked != d->g) {'
SAB_AFTER='    if (true) {   /* SABOTAGE S5040 */'
