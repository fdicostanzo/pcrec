#!/usr/bin/env bash
# S4889 ([FACTS-POSMASS], lane posmass) -- the run comparison forgets that it already scanned a position set, so every comparison scans up to 64 sets again (the cost the row was filed on).
# Same answers, so no answer-level check can see it. Detector: tests/resource Section 1f, which counts the work (WALKWORK runpos) and needs no clock.
SAB_ID='S4889-run_position_scanned_every_ask'
SAB_FILE='src/facts/req.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:walk"
SAB_DESC='rn_pos_row scans a position set again on every ask instead of answering from the table: correct answers, hundreds of 256-member scans per literal byte; tests/resource Section 1f counts them'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4889.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case runpos '"'"'|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (r->pos) return r;'
SAB_AFTER='    if (r->pos) { t->scans++; r->mass = pcrec_find_pos_mass(w->rate, p); return r; }   /* SABOTAGE S4889 */'
