#!/usr/bin/env bash
# S4753 (lane lmspine, 2026-12-21) -- lm_flatten recurses down the A_CAT spine, one C frame per top-level element, instead of iterating.
#
# WHAT IT BREAKS. K148: the count and the fill of the top-level elements recurse on the left child again.
# Answers and emitted bytes are unchanged; only the compile's own cost sees it.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh's row
# "100000 zero-width assertions between two classes" (killed by signal).
SAB_ID="S4753-lmwalk-flatten-recurses"
SAB_FILE="src/gen/lmwalk.c"
SAB_SUITES="compilestack"
SAB_DESC='lm_flatten recurses down the A_CAT spine, one C frame per top-level element, instead of iterating'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4753."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    PCREC_SPINE_EACH(e, a, A_CAT) {
        if (e->k == A_CAT) { end = lm_flatten(e, el, end); continue; }
        end--;
        if (el) el[end] = (Ast *)e;
    }
    return end;'
SAB_AFTER='    if (a->k == A_CAT) {   /* SABOTAGE S4753 */
        int at = lm_flatten(a->l, el, end + lm_flatten(a->r, NULL, 0));
        lm_flatten(a->r, el, end);
        return at;
    }
    end--;
    if (el) el[end] = (Ast *)a;
    return end;'
