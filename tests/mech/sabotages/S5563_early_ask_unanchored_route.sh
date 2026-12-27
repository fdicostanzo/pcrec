#!/usr/bin/env bash
# S5563 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- A PASS ASKS FOR THE NECESSARY RUN BEFORE THE UNANCHORED SCAN'S
# MACHINE IS BUILT. The seal E4 is not passed yet, so every such compile stops with the internal error; the
# ask is never answered `absent`.
SAB_ID="S5563-early-ask-unanchored-route"
SAB_FILE="src/core/compile.c"
SAB_SUITES="dfastamps"
SAB_DESC='the driver asks for the necessary run ahead of the unanchored scan'\''s machine'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5563."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                pcrec_build_min_dfa(&cx, &pcrec_bs_search, &cx.job->nfa,
                                    &cx.job->dfa, cx.job->nfa.start);
'
SAB_AFTER='                (void)pcrec_fact_req_whole_run(&cx);   /* SABOTAGE S5563 */
                pcrec_build_min_dfa(&cx, &pcrec_bs_search, &cx.job->nfa,
                                    &cx.job->dfa, cx.job->nfa.start);
'
