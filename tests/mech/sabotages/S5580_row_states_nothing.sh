#!/usr/bin/env bash
# S5580 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- A ROW OF THE START TABLE STATES NO ANSWER: its slot is written in the bare
# form, so whose search stands for the test is the field's zero. The build stops.
SAB_ID="S5580-row-states-nothing"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='a LOCATE row is written without SAYS_LOCATE(..)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5580."
SAB_EXPECT=BUILD-REFUSED
SAB_REFUSAL_RE='does not state its answers'
SAB_COUNT=1
SAB_BEFORE='    { .c = { "composite", 0, cand_always }, SAYS_LOCATE(CLP_NEXT, NULL),'
SAB_AFTER='    { .c = { "composite", 0, cand_always }, .slot = CAND_SLOT_LOCATE,   /* SABOTAGE S5580 */'
