#!/usr/bin/env bash
# S5023 (lane classfold, 2026-12-22, K211) -- a widened class is hashed at every fold, not once a pass.
#
# WHAT IT BREAKS. K211: n folds at one position read the growing class n times. No answer moves.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (letters, `classeq`): 4 steps a letter allowed.
SAB_ID="S5023-altnf-class-settled-at-every-fold"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a widened class is hashed at every fold, not once a pass'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5023."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (!dup) anf_fold(r, &b[into], &b[j], p);
'
SAB_AFTER='            if (!dup) { anf_fold(r, &b[into], &b[j], p); anf_settle(r, p); }   /* SABOTAGE S5023 */
'
