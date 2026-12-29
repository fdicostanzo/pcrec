#!/usr/bin/env bash
# S5900 (lane suitefix, 2026-12-29, K197) -- a split looks up every class of the branch part it takes.
#
# WHAT IT BREAKS. K197 in work only: the letters of every branch are hashed again at each level of the factoring, with no
# copy kept, so no memory ceiling sees it and the whole compile costs a tenth of a second more, which no CPU limit can judge.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g, the `classeq` count lines of stair and mstair.
SAB_ID="S5900-altnf-split-reads-classes-again"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a split looks up every class of the branch part it takes'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5900."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    AnfSeq v = { s->el + from, s->cl + from, n, n == 1 ? s->el[from] : NULL };'
SAB_AFTER='    AnfSeq v = { s->el + from, s->cl + from, n, n == 1 ? s->el[from] : NULL };
    for (int i = 0; i < n; i++)   /* SABOTAGE S5900 */
        if (v.el[i]->k == A_CLASS) v.cl[i] = anf_cls_of(r, v.el[i]->u.cls.iv, v.el[i]->u.cls.n);'
