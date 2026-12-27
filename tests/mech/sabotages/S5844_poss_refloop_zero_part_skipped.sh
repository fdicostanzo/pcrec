#!/usr/bin/env bash
# S5844 (K265, review r403 F3, lane refloop) -- the position automaton steps over a {0} part, so a loop with its only reference there gets a verdict cap_index has excluded
SAB_ID='S5844-poss_refloop_zero_part_skipped'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='the position automaton steps over a {0} part, so a loop with its only reference there gets a verdict cap_index has excluded'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5844. Witness: (?:b(c?)k(?:\1){0})+\1 on bkbck'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        gk_build(g, a->l, r);'
SAB_AFTER='        if (a->u.rep.rmax == 0) { *r = gk_parts_empty(true); goto done; }   /* SABOTAGE S5844 */
        gk_build(g, a->l, r);'
