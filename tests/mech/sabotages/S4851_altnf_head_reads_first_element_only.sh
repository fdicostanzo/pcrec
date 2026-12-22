#!/usr/bin/env bash
# S4851 (lane altboundfix, 2026-12-22, review r283) -- the adjacency head of a branch is read off its first element alone.
#
# WHAT IT BREAKS. F2, a wrong answer: in `c|ac?|a` the last branch moves up past `ac?`, and `ac` matches `a` alone.
#
# WHERE IT IS SEEN. tests/altcls/altnf_rules.rxt, the block of `c|ac?|a`.
SAB_ID="S4851-altnf-head-reads-first-element-only"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='the adjacency head of a branch is read off its first element alone'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4851."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (s->n == 1) return anf_head(r, s->el[0]);'
SAB_AFTER='    if (s->n >= 1) return anf_head(r, s->el[0]);   /* SABOTAGE S4851 */'
