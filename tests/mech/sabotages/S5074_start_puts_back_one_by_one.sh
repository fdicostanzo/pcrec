#!/usr/bin/env bash
# S5074 (lane bool7cmemo, 2026-12-23; review r305) -- START PUTS THE MEMBERS ABOVE ITS OWN BACK ONE AT A TIME (r300 F1).
#
# No answer moves; lookaround patterns compiled up to x1.7 slower. Detector: the `edits` pins count the insertions,
# 7,860 for 840 at 40 equal lookaheads.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5074-start-puts-back-one-by-one"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='pay_add calls obl_insert once for each pending member above its own, where it copies them in one block'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5074."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]!aab[)]", "a[?][)][{]50[}]"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    memcpy(tmp + 2 * n, o + 2 * head, (size_t)(nobl - head) * 2 * sizeof(int));
    n += nobl - head;
'
SAB_AFTER='    for (int i = head; i < nobl; i++) n = obl_insert(pr, tmp, n, o[2 * i], o[2 * i + 1]);
'
