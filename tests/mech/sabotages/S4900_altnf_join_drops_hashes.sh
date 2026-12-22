#!/usr/bin/env bash
# S4900 (lane altboundfix2, 2026-12-22, review r287) -- joining two element sequences does not copy the hashes of the second.
#
# WHAT IT BREAKS. F7d: equal positions stop looking equal, so a fold is lost (never a wrong one: the comparison decides).
#
# WHERE IT IS SEEN. tests/altcls/run_altcls_tests.sh (the joinhash stamp).
SAB_ID="S4900-altnf-join-drops-hashes"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="altcls"
SAB_DESC='joining two element sequences does not copy the hashes of the second'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4900."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        memcpy(s.ph + an, b->ph + from, (size_t)bn * sizeof *s.ph);'
SAB_AFTER='        memset(s.ph + an, 0, (size_t)bn * sizeof *s.ph);   /* SABOTAGE S4900 */'
