#!/usr/bin/env bash
# S4908 (lane ledgerbuild, 2026-12-22, K196) -- the slots of a repeated body are counted for one copy only.
#
# WHAT IT BREAKS. The slot layout is too small; the count check after emission refuses it.
#
# WHERE IT IS SEEN. tests/vm, any replicated body that owns a slot: `(a+b){3}` is refused for the count.
SAB_ID="S4908-repeat-counts-not-multiplied"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="vm"
SAB_DESC='the slots of a repeated body are counted for one copy only'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4908."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        *fam[i] = (int)vm_copied(fam0[i], *fam[i], copies, VM_SLOTS_MOST);'
SAB_AFTER='        *fam[i] = (int)vm_copied(fam0[i], *fam[i], 1, VM_SLOTS_MOST);   /* SABOTAGE S4908 */'
