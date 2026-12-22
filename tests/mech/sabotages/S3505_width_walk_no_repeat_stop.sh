#!/usr/bin/env bash
# S3505 (K159, lane k159fix; docs/dev/known_issues.md K159) -- the width walk re-expands its whole frontier at every depth, up to the state count, before it answers (n closures of an n-state frontier).
# RE-AIMED 2026-12-22 (lane quadwalk, [KSET-QUAD]): the repeated-frontier stop it removed is gone (no state is expanded twice, so there is no repeat to stop at); the plant now puts the depth-by-depth rescan itself back in front of the visit. The answers do not move.
# Detectors: run_facts_checks.sh [facts-width-cpu] (nested + 14 deep under 5 CPU seconds) and tests/resource Section 1f, which counts the states expanded (WALKWORK width) on the counted alternations.
SAB_ID='S3505-width-walk-no-repeat-stop'
SAB_FILE='src/facts/kset.c'
SAB_SUITES='facts resource'
SAB_DESC='pcrec_width_walk steps the whole frontier again at every depth (K159 and [KSET-QUAD] restored; width answers unchanged)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3505.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case width '"'"'|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (long long j = 0;; j++) {
        if (w.accept && *bmin < 0) *bmin = j;'
SAB_AFTER='    for (int j = 0; j <= nfa->n && w.ncur > 0; j++) wadvance(&w, next);   /* SABOTAGE S3505 */
    { long long k = w.steps; wstart(cx, &w, nfa); w.steps += k; }
    for (long long j = 0;; j++) {
        if (w.accept && *bmin < 0) *bmin = j;'
