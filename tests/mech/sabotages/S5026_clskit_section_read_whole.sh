#!/usr/bin/env bash
# S5026 (lane classfold, 2026-12-22, K212) -- the page price of a section reads all its intervals again.
#
# WHAT IT BREAKS. K212: 64 sections an interval, each read whole, more than ten times the work of the kit on a class of hundreds of intervals. No byte moves.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1j (`clskit`): 6 steps a section allowed.
SAB_ID="S5026-clskit-section-read-whole"
SAB_FILE="src/gen/clskit.c"
SAB_SUITES="resource"
SAB_DESC='the page price of a section reads all its intervals again'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5026."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    while (w->i > i) page_extend(w);
'
SAB_AFTER='    memset(w->seen, 0, sizeof w->seen);   /* SABOTAGE S5026 */
    page_start(w, w->j);
    while (w->i > i) page_extend(w);
'
