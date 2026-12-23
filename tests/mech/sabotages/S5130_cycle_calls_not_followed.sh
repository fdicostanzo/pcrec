#!/usr/bin/env bash
# S5130 (K219) -- the walk does not follow a call to a target of the same cycle, taking what is known from below the cycle for its whole reach: a save set misses what the rest of the cycle writes, and answers are wrong; tests/recursion.
SAB_ID='S5130-cycle_calls_not_followed'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness recursion'
SAB_DESC='the walk does not follow a call to a target of the same cycle, taking what is known from below the cycle for its whole reach: a save set misses what the rest of the cycle writes, and answers are wrong; tests/recursion'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5130.'
SAB_HARNESS_TARGET='tests/recursion'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (!v->in_rgn[c[k]]) vm_reach_add(v, c[k]);'
SAB_AFTER='            if (!v->in_rgn[c[k]] && !pcrec_callgraph_same_cycle(v->cg, j, c[k])) vm_reach_add(v, c[k]);   /* SABOTAGE S5130 */'
