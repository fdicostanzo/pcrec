#!/usr/bin/env bash
# S5027 (lane classfold, 2026-12-22, K212) -- every page mask starts its search at one slot.
#
# WHAT IT BREAKS. K212: a section walks past every mask seen before it. No byte moves.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1j (`clskit`): 6 steps a section allowed.
SAB_ID="S5027-clskit-page-masks-in-one-slot"
SAB_FILE="src/gen/clskit.c"
SAB_SUITES="resource"
SAB_DESC='every page mask starts its search at one slot'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5027."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    unsigned s = (unsigned)((m ^ (m >> 32)) * 0x9e3779b97f4a7c15u >> 32);
'
SAB_AFTER='    unsigned s = 0;   /* SABOTAGE S5027 */
'
