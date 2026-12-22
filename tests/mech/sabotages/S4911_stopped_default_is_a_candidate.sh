#!/usr/bin/env bash
# S4911 (lane ledgerbuild, 2026-12-22, K196) -- a stopped default attempt stands as a candidate of size zero.
#
# WHAT IT BREAKS. Factors that cannot beat a size of zero are passed over, so the pattern ships at a larger K
# than the smallest artifact needs.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "a stopped default is no candidate".
SAB_ID="S4911-stopped-default-is-a-candidate"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='a stopped default attempt stands as a candidate of size zero'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4911."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !ok[best] || nodes[i] < nodes[best] ||'
SAB_AFTER='    return nodes[i] < nodes[best] ||   /* SABOTAGE S4911 */'
