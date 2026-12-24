#!/usr/bin/env bash
# S5309 (K249, lane needbyte) -- THE HANDOFF IGNORES WHOSE FRONT RUNS THE PRE-CHECK (r336 F19): the walk
# would be handed a start it never reads, and its emitter refuses that as an internal error.
# Detector: tests/codegen/run_landmark_walk.sh (arm landwalk; REQ_HANDOFF, and the compile).
SAB_ID='S5309-handoff_on_a_front_without_first'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='landwalk'
SAB_DESC='the handoff row admits a body whose front never asks FIRST'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5309.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?<=q)@(?:a|b)*z" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5309'
SAB_REACH_EXPECT='REACH-S5309'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='u.locate.nomatch ||
        !cand_front_first(cx))'
SAB_AFTER='u.locate.nomatch ||
        (0 && !cand_front_first(cx)))'
