#!/usr/bin/env bash
# S4934 (lane eqclass, 2026-12-22, K203) -- two branches are compared interval by interval, as before the class records.
#
# WHAT IT BREAKS. K203: each comparison of two branches with one key walks every interval of every position, and no limit sees it.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (cube), a count of the intervals read against a number computed from the pattern. No answer moves.
SAB_ID="S4934-altnf-classes-compared-by-interval"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:altnf"
SAB_DESC='two branches are compared interval by interval, as before the class records'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4934."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    int d = a->w == b->w ? anf_key_diff(a, b, p) : 0;'
SAB_AFTER='    int d = 0;   /* SABOTAGE S4934 */
    if (a->w == b->w)
        while (d < a->w && (d == p || anf_cls_eq(r, a->pos[d], b->pos[d]))) d++;'
