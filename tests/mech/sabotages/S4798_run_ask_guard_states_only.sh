#!/usr/bin/env bash
# S4798 (lane lookrm, 2026-12-22; re-aimed by lane joinphase1, 2026-12-26) -- "THE FORWARD MACHINE IS BUILT" IS
# READ OFF ITS STATES. A finished anchored machine can have none (`^\B\b` matches nothing), so the driver would not pass
# the seal E4 on the compile of such a pattern, which is refused with an internal error. Detector:
# tests/codegen/run_dfa_stamps.sh, the empty-engine manifest.
SAB_ID="S4798-run-ask-guard-states-only"
SAB_FILE="src/core/compile.c"
SAB_SUITES="dfastamps"
SAB_DESC='the seal E4 is passed only where the forward machine has states, so a pattern whose finished machine is empty is refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4798."
SAB_REACH_POP='tests/codegen/run_dfa_stamps.sh|[\\]B[\\]b|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                pcrec_build_min_dfa(&cx, &pcrec_bs_attempt, &cx.job->nfa,
                                    &cx.job->dfa, cx.job->nfa.start);
                pcrec_facts_seal_e4(&cx);'
SAB_AFTER='                pcrec_build_min_dfa(&cx, &pcrec_bs_attempt, &cx.job->nfa,
                                    &cx.job->dfa, cx.job->nfa.start);
                if (cx.job->dfa.n > 0) pcrec_facts_seal_e4(&cx);   /* SABOTAGE S4798 */'
