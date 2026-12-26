#!/usr/bin/env bash
# S5579 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- ONLY THE RUN IS ASKED OF THE SEARCH MACHINE, the bytes of the necessary set are
# not. Detector: tests/core/scan_asks_check.py, the witness `(?=(a))[ax].*y`, which states no run.
SAB_ID="S5579-needs-bytes-not-asked"
SAB_FILE="src/facts/kset.c"
SAB_SUITES="core"
SAB_DESC='the bytes of the necessary set are not asked of the search machine'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5579."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (set->bits[b >> 3] & one[b >> 3] && !pcrec_nfa_needs_run(cx, nfa, pos, 1))'
SAB_AFTER='        if (false && set->bits[b >> 3] & one[b >> 3] && !pcrec_nfa_needs_run(cx, nfa, pos, 1))   /* SABOTAGE S5579 */'
