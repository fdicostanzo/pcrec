#!/usr/bin/env bash
# S5582 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- A ROW THAT IS ITS MACRO AND NOTHING ELSE: no name, no route, so no walk reaches
# it and the build is content. Detector: tests/codegen/cand_rows_check.py, [cand-row-ties].
SAB_ID="S5582-row-is-its-macro-alone"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="candrows"
SAB_DESC='a row of the start table states its answers and has neither a name nor a route'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5582."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { .c = { "composite", 0, cand_always }, SAYS_LOCATE(CLP_NEXT, NULL),'
SAB_AFTER='    { SAYS_LOCATE(CLP_NEXT, NULL) },   /* SABOTAGE S5582 */
    { .c = { "composite", 0, cand_always }, SAYS_LOCATE(CLP_NEXT, NULL),'
