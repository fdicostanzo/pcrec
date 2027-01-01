#!/usr/bin/env bash
# S5180 (K219, review r310) -- a group taken out of the walk keeps its mark, so it is not put in again: save sets miss it, answers are wrong or the compile dies of an internal error; tests/recursion, and tests/resource group possess, which asks for the refusal by its own text.
SAB_ID='S5180-group_marks_left_set'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness recursion resource'
SAB_GROUPS="resource:possess,walk"
SAB_DESC='a group taken out of the walk keeps its mark, so it is not put in again: save sets miss it, answers are wrong or the compile dies of an internal error; tests/recursion, and tests/resource group possess, which asks for the refusal by its own text'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5180.'
SAB_HARNESS_TARGET='tests/recursion'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        v->in_grp[g] = false;
'
SAB_AFTER='        /* SABOTAGE S5180 */
'
