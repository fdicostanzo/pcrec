#!/usr/bin/env bash
# S5028 (lane classfold, 2026-12-22, K211) -- the heads of an alternation are united one by one.
#
# WHAT IT BREAKS. K211, a sibling: each union keeps a copy of the growing class. No answer moves.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (heads, `headjoin`): 2 log2 N intervals a branch allowed.
SAB_ID="S5028-altnf-heads-united-one-by-one"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:altnf"
SAB_DESC='the heads of an alternation are united one by one'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5028."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (unsigned c = n; c & 1; c >>= 1) h = anf_head_join(r, h, part[--top]);
'
SAB_AFTER='        if (n) h = anf_head_join(r, h, part[--top]);   /* SABOTAGE S5028 */
'
