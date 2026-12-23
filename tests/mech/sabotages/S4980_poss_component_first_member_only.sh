#!/usr/bin/env bash
# S4980 (lane possquad) -- a component of contexts that read each other takes the value of its first member alone, so mutual recursion loses a follow (K210).
SAB_ID='S4980-poss_component_first_member_only'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/recursion/k210.rxt'
SAB_DESC='a component of contexts that read each other takes the value of its first member alone, so mutual recursion loses a follow (K210)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4980.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (int i = coff[c]; i < coff[c + 1]; i++) {
            const int v'
SAB_AFTER='        for (int i = coff[c]; i < coff[c] + 1; i++) {   /* SABOTAGE S4980 */
            const int v'
