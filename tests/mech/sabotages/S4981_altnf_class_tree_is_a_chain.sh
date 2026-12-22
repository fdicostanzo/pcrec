#!/usr/bin/env bash
# S4981 (lane eqclassfix, 2026-12-22, review r297) -- the tree of class records never branches, so a lookup walks every record before it.
#
# WHAT IT BREAKS. F1/F5: no limit sees the walk (only records of one hash are charged), so it grows with the square of the distinct classes. No answer moves.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (bucket, `classfind`): the records walked past, against 16 a lookup.
SAB_ID="S4981-altnf-class-tree-is-a-chain"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='the tree of class records never branches, so a lookup walks every record before it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4981."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='slot = &(*slot)->kid[bits >> 62], bits <<= 2)'
SAB_AFTER='slot = &(*slot)->kid[0], bits <<= 2)   /* SABOTAGE S4981 */'
