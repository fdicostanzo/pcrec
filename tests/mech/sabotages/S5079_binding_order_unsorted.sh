#!/usr/bin/env bash
# S5079 (K213) -- definitions bind in the order of the pending list, last reference first.
SAB_ID='S5079-binding_order_unsorted'
SAB_FILE='src/parse/rxt_compose.c'
SAB_SUITES='resource'
SAB_DESC='the wanted definitions are not sorted by offset: same matches, other hidden group numbers; tests/resource Section 1f'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5079.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|binding order: the leftmost name first|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (n > 1) qsort(w, n, sizeof *w, rc_wanted_cmp);
'
SAB_AFTER='    (void)rc_wanted_cmp;   /* SABOTAGE S5079 */
'
