#!/usr/bin/env bash
# S5043 (lane bool7cfix, 2026-12-22; review r300) -- START LOSES THE MEMBERS ABOVE ITS OWN WHEN ONE IS PENDING BELOW (F3).
#
# S5010 drops them always; this needs an earlier and a later lookahead pending at once. Detector: `named`,
# `(?=[ab]{1,3}c)(?:(?:[ab]&[ab])(?!ba))+c` on `abac`, and its `&~` twin; the families have no such program.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5043-start-loses-members-above"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='pay_add puts the later obligations back only when a span has none pending below it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5043."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]=[[]ab[]][{]1,3[}]c[)]|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    memcpy(tmp + 2 * n, o + 2 * head, (size_t)(nobl - head) * 2 * sizeof(int));
    n += nobl - head;
'
SAB_AFTER='    if (!head || (ChkSide)pr->nfa->chks[c].side != CHK_SPAN) {
        memcpy(tmp + 2 * n, o + 2 * head, (size_t)(nobl - head) * 2 * sizeof(int));
        n += nobl - head;
    }
'
