#!/usr/bin/env bash
# S5581 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- A ROW OF THE START TABLE LEAVES ONE ANSWER OUT. The build stops.
SAB_ID="S5581-row-leaves-one-answer-out"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='a LOCATE row gives SAYS_LOCATE(..) one argument of two'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5581."
SAB_EXPECT=BUILD-REFUSED
SAB_REFUSAL_RE='requires 2 arguments'
SAB_COUNT=1
SAB_BEFORE='    { .c = { "composite", 0, cand_always }, SAYS_LOCATE(CLP_NEXT, NULL),'
SAB_AFTER='    { .c = { "composite", 0, cand_always }, SAYS_LOCATE(CLP_NEXT),   /* SABOTAGE S5581 */'
