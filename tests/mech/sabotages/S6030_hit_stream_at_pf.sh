#!/usr/bin/env bash
# S6030 -- R-70: the DFA prefilter's FIND states the hit stream (mf_site.hit_stream), which only the landmark walk's
# LMHIT site may: the prefilter's byte loop is rotated, a byte move R-70 forbids outside the walk (untimed there).
# (Lane r70, 2026-12-31; kit ruling R-2: a row that sets the fact at a non-LMHIT site.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk; R-71: under the lever --memfn=walk-rotated): the `pf`
# witness `\d[a-z]+\d`'s FORCED artifact holds a rotated loop, and the lever moves it (review r451 FORM-2).
# REACH (review r451 FORM-1) probes the FORCED artifact: the plain FIND loop prints on the clean tree, not on the plant.
SAB_ID="S6030-hit-stream-at-pf"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="landwalk"
SAB_DESC='the DFA prefilter FIND states the hit stream: its byte loop is rotated outside the landmark walk'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6030."
SAB_REACH='"$PCREC" --features all -p rx --memfn=walk-rotated -o "$REACH_TMP/o.c" --pattern "\\d[a-z]+\\d" && grep -q "while (scan_position < subject_length && !rx_[a-z_]*\[subject\[scan_position\]\]) scan_position++;" "$REACH_TMP/o.c" && echo REACH-S6030'
SAB_REACH_EXPECT='REACH-S6030'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                        .kind = site_kind_of(cx, hat ? SKS_HAT : SKS_PF),'
SAB_AFTER='                        .kind = site_kind_of(cx, hat ? SKS_HAT : SKS_PF), .stream = true,   /* SABOTAGE S6030 */'
