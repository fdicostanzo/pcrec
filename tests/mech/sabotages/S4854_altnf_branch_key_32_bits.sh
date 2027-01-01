#!/usr/bin/env bash
# S4854 (lane altboundfix, 2026-12-22, review r283) -- a branch key has 32 bits.
#
# WHAT IT BREAKS. F3: 4,096 words with one key are left unmerged.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (lowkey).
SAB_ID="S4854-altnf-branch-key-32-bits"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:altnf"
SAB_DESC='a branch key has 32 bits'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4854."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return p < 0 ? b->sum : b->sum - anf_mix(b->cl[p]->h, p);'
SAB_AFTER='    return (p < 0 ? b->sum : b->sum - anf_mix(b->cl[p]->h, p)) & 0xffffffffu;   /* SABOTAGE S4854 */'
