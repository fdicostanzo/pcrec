#!/usr/bin/env bash
# S6031 -- R-70: the VM hat's seek states the hit stream (mf_site.hit_stream), which only the landmark walk's LMHIT
# site may: the attempt loop's byte loop is rotated, a byte move R-70 forbids outside the walk (untimed there).
# (Lane r70, 2026-12-31; kit ruling R-2.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk; R-71: under the lever --memfn=walk-rotated): the `vmhat`
# witness `[a-c]x(?=y)` at --engine=vm: its FORCED artifact holds a rotated loop, and the lever moves it (review r451 FORM-2).
# REACH (review r451 FORM-1) probes the FORCED artifact: the plain seek loop prints on the clean tree, not on the plant.
SAB_ID="S6031-hit-stream-at-vm-hat"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="landwalk"
SAB_DESC='the VM hat seek states the hit stream: its byte loop is rotated outside the landmark walk'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6031."
SAB_REACH='"$PCREC" --features all -p rx --engine=vm --memfn=walk-rotated -o "$REACH_TMP/o.c" --pattern "[a-c]x(?=y)" && grep -q "while (attempt_position < subject_length && !rx_start_set\[subject\[attempt_position\]\]) attempt_position++;" "$REACH_TMP/o.c" && echo REACH-S6031'
SAB_REACH_EXPECT='REACH-S6031'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                        .kind = MF_SK_VM_ATTEMPT };'
SAB_AFTER='                        .kind = MF_SK_VM_ATTEMPT, .stream = true };   /* SABOTAGE S6031 */'
