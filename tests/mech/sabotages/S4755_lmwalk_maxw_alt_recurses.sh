#!/usr/bin/env bash
# S4755 (lane lmspine, 2026-12-21) -- lm_maxw recurses down the A_ALT spine, one C frame per alternative, instead of iterating.
#
# WHAT IT BREAKS. K148's alternation twin: the width of one element that is a long alternation recurses on the left child again.
# Answers and emitted bytes are unchanged; only the compile's own cost sees it.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh's row
# "4000 unfactorable alternatives in an optional group" (killed by signal on the 96 KB thread).
SAB_ID="S4755-lmwalk-maxw-alt-recurses"
SAB_FILE="src/gen/lmwalk.c"
SAB_SUITES="compilestack"
SAB_DESC='lm_maxw recurses down the A_ALT spine, one C frame per alternative, instead of iterating'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4755."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        PCREC_SPINE_EACH(e, a, A_ALT) {
            if ((l = lm_maxw(e)) < 0) return -1;
            if (l > w) w = l;
        }
        return w;'
SAB_AFTER='        l = lm_maxw(a->l); w = lm_maxw(a->r);   /* SABOTAGE S4755 */
        return l < 0 || w < 0 ? -1 : l > w ? l : w;'
