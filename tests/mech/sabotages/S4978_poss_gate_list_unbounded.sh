#!/usr/bin/env bash
# S4978 (lane possquad) -- the list of different gates a continuation carries has no bound, so every quantifier reads every gate behind it, whatever their number; tests/resource Section 1h counts it (K206).
SAB_ID='S4978-poss_gate_list_unbounded'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_DESC='the list of different gates a continuation carries has no bound, so every quantifier reads every gate behind it, whatever their number; tests/resource Section 1h counts it (K206)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4978.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^read -r pgn. pgs. .*possgates 4(096|200)|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (d->g->len == PCREC_MAX_POSS_GATES) {'
SAB_AFTER='        if (false) {   /* SABOTAGE S4978 */'
