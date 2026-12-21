#!/usr/bin/env bash
# S4754 (lane lmspine, 2026-12-21) -- lm_maxw recurses down the A_CAT spine, one C frame per element, instead of iterating.
#
# WHAT IT BREAKS. K148: the width of one element that is itself a long concatenation recurses on the left child again.
# Answers and emitted bytes are unchanged; only the compile's own cost sees it.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh's row
# "100000 zero-width assertions inside an optional group" (killed by signal).
SAB_ID="S4754-lmwalk-maxw-cat-recurses"
SAB_FILE="src/gen/lmwalk.c"
SAB_SUITES="compilestack"
SAB_DESC='lm_maxw recurses down the A_CAT spine, one C frame per element, instead of iterating'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4754."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        PCREC_SPINE_EACH(e, a, A_CAT) {
            if ((l = lm_maxw(e)) < 0) return -1;
            w += l;
        }
        return w;'
SAB_AFTER='        l = lm_maxw(a->l); w = lm_maxw(a->r);   /* SABOTAGE S4754 */
        return l < 0 || w < 0 ? -1 : l + w;'
