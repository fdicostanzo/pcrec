#!/usr/bin/env bash
# S5036 (lane possquadfix, review r299) -- a link does not compare its successors with what the position already had, so a body whose back edge and exit share a byte counts as unambiguous (F6).
SAB_ID='S5036-poss_link_union_unseen'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/possessify/k206.rxt'
SAB_REACH_POP='tests/possessify/k206.rxt|^pattern \(z\)\(\?:b(a|\(\?:a.c\))\+|2'
SAB_DESC='a link does not compare its successors with what the position already had, so a body whose back edge and exit share a byte counts as unambiguous (F6)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5036.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (overlap || bs_intersects(u, g->funion[p])) g->conflict'
SAB_AFTER='        if (overlap) /* SABOTAGE S5036 */ g->conflict'
