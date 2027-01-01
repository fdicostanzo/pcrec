#!/usr/bin/env bash
# S6034 -- R-70: find_site does not carry the FIND's hit stream into the mf_site it states: the LMHIT site reaches
# the kit with hit_stream 0 and the walk's loop is the plain `while`.
# (Lane r70, 2026-12-31.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk): every `walk` witness's forced artifact
# (`--memfn=walk-rotated`) lacks the rotated loop, and (R-72: ON by default) the default artifact lacks the walk
# macro's #if block and its use (review r454 F6: the lever was OFF by default at R-71).
# REACH (review r451 FORM-1) probes the FORCED artifact for the rotated line (S6076's shape): it prints on the clean tree,
# not on the plant (the old probe's plain table read is in both loop forms, so it never told them apart).
SAB_ID="S6034-hit-stream-not-copied"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="landwalk"
SAB_DESC='find_site drops the hit stream fact: the landmark walk is not rotated'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6034."
SAB_REACH='"$PCREC" --features all -p rx --memfn=walk-rotated -o "$REACH_TMP/o.c" --pattern "(?:a+)+b" -i --no-captures && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "!rx_landmark_bytes\[subject\[landmark_position\]\], 1)) do landmark_position++; while" "$REACH_TMP/o.c" && echo REACH-S6034'
SAB_REACH_EXPECT='REACH-S6034'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    s->hit_stream = f->stream;'
SAB_AFTER='    (void)f->stream;   /* SABOTAGE S6034 */'
