# S3827 -- [CHECKERS] U2c-1 review r158 IDTAB-CMP-UNPLANTED (lane u2c1fix, 2026-12-03): the one generation memo (`memo_slot`, keyed (state, context, payload)) ignores the payload in its hash AND its compare, so a product walk treats a thread with a new payload as already expanded and drops it.
#
# TWO EDITS, one defect (r155 ACCEPT-1: a compare-only plant is hash-masked). The walk's own
# memo always carries payload 0, so only the checker product's two memos can see it.
# Detector: tests/core/product_check.c (core). Drilled on lane u2c1fix's tree: product_check
# 296 passed / 20 FAILED (pinned 309), first `a+?(?=a?b) search` ("aaab": got 3, libpcre2 2).
SAB_ID="S3827-memo-ignores-payload"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the generation memo hashes and compares (state, context) but not the payload: a product thread reaching a state with a different payload is dropped as already expanded'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3827."
SAB_REACH_POP="tests/core/product_check.c|a\+\?\(\?=a\?b\)|1"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    size_t i = hash_slot(k ^ ((uint64_t)p * 0x9e3779b97f4a7c15ull), m->cap);'
SAB_AFTER='    size_t i = hash_slot(((void)p, k), m->cap);   /* SABOTAGE S3827 */'
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='    while (m->gen[i] == m->g && (m->key[i] != k || m->pid[i] != p))'
SAB_AFTER2='    while (m->gen[i] == m->g && m->key[i] != k)   /* SABOTAGE S3827 */'
