#!/usr/bin/env bash
# S4965 (lane ledgerfix, 2026-12-22, K196) -- the chains of a repeated body are weighed for one copy only when an artifact decides about its islands.
#
# WHAT IT BREAKS. The islands are given up for chains that do not fit, and the artifact is 1.7 times larger.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "islands: a repeated body".
SAB_ID="S4965-island-chains-counted-once"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="sizeterm"
SAB_DESC='the chains of a repeated body are weighed for one copy only when an artifact decides about its islands'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4965."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        *sum[i] = vm_copied(sum0[i], *sum[i], copies, LLONG_MAX / 2);'
SAB_AFTER='        if (sum[i] != &v->isl_chain_sum) *sum[i] = vm_copied(sum0[i], *sum[i], copies, LLONG_MAX / 2);   /* SABOTAGE S4965 */'
