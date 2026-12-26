#!/usr/bin/env bash
# S5583 (lane joinp1fix, 2026-12-26; review r389 F1) -- A READER ASKS WHETHER THE SCAN'S SPAN IS THE MATCH'S BEFORE
# THE MACHINES ARE FINAL. `Nfa.erased` is not written yet, so the answer would be a quiet "yes"; the accessor
# refuses the ask until E5, so every such compile stops with the internal error.
SAB_ID="S5583-scan-asked-before-final"
SAB_FILE="src/core/compile.c"
SAB_SUITES="dfastamps"
SAB_DESC='the driver asks what the scan'\''s span proves ahead of the unanchored scan'\''s machine'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5583."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                pcrec_build_min_dfa(&cx, &pcrec_bs_search, &cx.job->nfa,
                                    &cx.job->dfa, cx.job->nfa.start);
'
SAB_AFTER='                (void)pcrec_scan_says(&cx, SCAN_ASK_LISTING_SPAN);   /* SABOTAGE S5583 */
                pcrec_build_min_dfa(&cx, &pcrec_bs_search, &cx.job->nfa,
                                    &cx.job->dfa, cx.job->nfa.start);
'
