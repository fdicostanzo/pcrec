#!/usr/bin/env bash
# S5840 (K265, review r403 F3, lane refloop) -- a loop whose body holds a reference counts as one that sets its groups, so loops beside it lose their mark (no answer moves)
SAB_ID='S5840-poss_refloop_counted'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='possessify'
SAB_DESC='a loop whose body holds a reference counts as one that sets its groups, so loops beside it lose their mark (no answer moves)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5840. Witness: (?:cb+(k*)\1)+ keeps 1 loop of 3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (F->nref != before)'
SAB_AFTER='                if (0)   /* SABOTAGE S5840 */'
