#!/usr/bin/env bash
# S4816 (lane altbound, 2026-12-22, K197 and K198) -- a merge pass reads the whole list, not the branches of its own width.
#
# WHAT IT BREAKS. K198: branches times the sum of the widths, uncharged.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1f (the widths witness, over the CPU budget).
SAB_ID="S4816-altnf-pass-reads-whole-list"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a merge pass reads the whole list, not the branches of its own width'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4816."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (live < 2) continue;
'
SAB_AFTER='            for (int p = w - 1; p >= 0 && live; p--) { m.counted = 0; anf_others(r, &m, w); }   /* SABOTAGE S4816 */
            if (live < 2) continue;
'
