#!/usr/bin/env bash
# S4897 (lane altboundfix2, 2026-12-22, review r287) -- the count of the whole list per width is priced as hashed reads.
#
# WHAT IT BREAKS. F1: two widths that take turns beside 100,000 duplicates spend the bound on a count that takes a fifth of a second; the list is then left nearly whole.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (dead).
SAB_ID="S4897-altnf-count-priced-as-reads"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='the count of the whole list per width is priced as hashed reads'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4897."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='anf_tick_reads(r, 1 + m->n / ANF_COUNTS_PER_READ);'
SAB_AFTER='anf_tick_reads(r, m->n);   /* SABOTAGE S4897 */'
