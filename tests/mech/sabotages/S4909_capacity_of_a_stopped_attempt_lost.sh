#!/usr/bin/env bash
# S4909 (lane ledgerbuild, 2026-12-22, K196) -- a stopped default attempt is recorded with a declared capacity of one.
#
# WHAT IT BREAKS. A smaller unroll factor ships an artifact that reaches less depth than the default declares.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "a stopped default's capacity is the floor", K=2.
SAB_ID="S4909-capacity-of-a-stopped-attempt-lost"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='a stopped default attempt is recorded with a declared capacity of one'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4909."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                st_fc[0] = cx.job->vm_frame_capacity;
                st_sc[0] = cx.job->vm_subject_ceiling;'
SAB_AFTER='                st_fc[0] = 1;
                st_sc[0] = (SubjectReach){ 1, 1 };   /* SABOTAGE S4909 */'
