#!/usr/bin/env bash
# S4120 -- [CHECKERS] U2e-2 (c) fix lane u2e2b3cfix (r172 CHECKS-1, 2026-12-04): `walk_end` drops the accept distance: every end the `^` walker passes is taken to be where the walk stands (the dist cell's `cell - 1` never taken off)
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `^a(?=bc)` on "abc" answers (0,3) where PCRE2 answers (0,1).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4120
SAB_ID='S4120-attempt-record-drops-distance'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='walk_end drops the accept distance: every end the `^` walker passes is taken to be where the walk stands'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4120.'
SAB_REACH='"$TREE/build/pcrec-harness" --engine=dfa -p rx --features all -o r.c --pattern "^a(?=bc)" && grep -q "last = at - 2;" r.c && echo REACH-ATTRECORD'
SAB_REACH_EXPECT='REACH-ATTRECORD'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !cell ? 0 : 1 + (avk->dist ? cell - 1 : 0) + past;'
SAB_AFTER='    return !cell ? 0 : 1 + past;   /* SABOTAGE S4120 */'
