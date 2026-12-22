#!/usr/bin/env bash
# S4856 (lane altboundfix, 2026-12-22, review r283) -- every merge takes new tables by width from the compile arena.
#
# WHAT IT BREAKS. F4: 724 MB for 200 rounds beside one branch of 200,000 letters.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (rounds, over the memory ceiling).
SAB_ID="S4856-altnf-width-tables-per-merge"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='every merge takes new tables by width from the compile arena'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4856."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (r->widthcap < maxw + 2) {'
SAB_AFTER='    if (maxw >= 0) {   /* SABOTAGE S4856 */'
