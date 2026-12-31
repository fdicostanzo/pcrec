#!/usr/bin/env bash
# S5477 (lane caretrm, RM-3; docs/design/caret_scan_design.md) -- the split admission does not count a multiline line start as a start anchor.
# Witness: tests/compound/check_declines.py, the named control(s) (?m)^a|b$ and x(?m:^)a|b$.
SAB_ID="S5477-split-some-misses-multiline"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:declines"
SAB_DESC='the split admission does not count a multiline line start as a start anchor'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5477."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|check_declines\.py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_nfa_has_start_anchor(&w->cx->job->nfa) &&'
SAB_AFTER='    bool some = false;
    const Nfa *n = &w->cx->job->nfa;
    for (int i = 0; i < n->n; i++)
        some |= !(n->st[i].k == N_CTX && n->st[i].ctxfn == CTXFN_MLINE_BOL) &&
                pcrec_bot_node(n->st[i].k == N_GSTART, n->st[i].k == N_CTX, n->st[i].ctxfn);
    return some &&'
