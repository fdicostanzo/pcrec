#!/usr/bin/env bash
# S4984 (lane eqclassfix, 2026-12-22, review r297) -- two branches ask for the record of each class where they are compared, not once when it enters.
#
# WHAT IT BREAKS. F4: every comparison hashes and confirms whole classes again. The intervals hashed and the intervals read rise together, so no ratio of the two sees it. No answer moves.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (cube, `classeq`): the intervals read, against 3 for each interval of the text.
SAB_ID="S4984-altnf-record-asked-per-comparison"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='two branches ask for the record of each class where they are compared, not once when it enters'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4984."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    int d = a->w == b->w ? anf_key_diff(a, b, p) : 0;'
SAB_AFTER='    int d = 0;   /* SABOTAGE S4984 */
    if (a->w == b->w)
        while (d < a->w && (d == p || anf_cls_of(r, a->cl[d]->iv, a->cl[d]->n) == anf_cls_of(r, b->cl[d]->iv, b->cl[d]->n))) d++;'
