#!/usr/bin/env bash
# S4816 (lane altbound, 2026-12-22, K197 and K198) -- a merge pass reads the whole list, not the branches of its own width.
#
# WHAT IT BREAKS. K198: branches times the sum of the widths, uncharged.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (the widths witness, over the CPU budget).
SAB_ID="S4816-altnf-pass-reads-whole-list"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a merge pass reads the whole list, not the branches of its own width'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4816."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (cnt[w] > 1) ws[nw++] = w;
'
SAB_AFTER='    {   /* SABOTAGE S4816 */
        for (int p = w; p-- > 0 && cnt[w]; )
            for (int i = 0; i < n; i++) m.other[i + 1] = m.other[i] + b[i].dead;
        if (cnt[w] > 1) ws[nw++] = w;
    }
'
