#!/usr/bin/env bash
# S4979 (lane possquad) -- two successors joined in one link are not compared with each other, so a body with two ends counts as unambiguous (K206).
SAB_ID='S4979-poss_link_overlap_unseen'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/possessify/k206.rxt'
SAB_DESC='two successors joined in one link are not compared with each other, so a body with two ends counts as unambiguous (K206)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4979.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (overlap || bs_intersects(u, g->funion[p]))'
SAB_AFTER='        if (bs_intersects(u, g->funion[p]))   /* SABOTAGE S4979 */'
