#!/usr/bin/env bash
# S4900 (lane altboundfix2, 2026-12-22, review r287) -- joining two element sequences copies the class records of the second instead of sharing them.
#
# WHAT IT BREAKS. F7d: equal positions stop looking equal, so a fold is lost (never a wrong one: distinct records are unequal).
#
# WHERE IT IS SEEN. tests/altcls/run_altcls_tests.sh (the joinhash stamp).
SAB_ID="S4900-altnf-join-copies-records"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="altcls"
SAB_DESC='joining two element sequences copies the class records of the second instead of sharing them'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4900."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        memcpy(s.cl + an, b->cl + from, (size_t)bn * sizeof *s.cl);'
SAB_AFTER='        for (int i = an; i < an + bn; i++)   /* SABOTAGE S4900 */
            if (b->cl[from + i - an]) s.cl[i] = memcpy(pcrec_arena_alloc(r->tmp, sizeof(AnfCls)), b->cl[from + i - an], sizeof(AnfCls));'
