#!/usr/bin/env bash
# S6036 -- R-70: kit_stream_check no longer refuses the hit stream on a site that is not FIND / STMT / ASSIGN.
# (Lane r70, 2026-12-31.)
# Detector: memfn/tests/run_g2_gate.sh (arm g2gate): g2_gen's refusal table case `hit-stream-off-stmt` (an EXPR/RETURN
# site stating it) renders.
SAB_ID="S6036-hit-stream-frame-unchecked"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="g2gate"
SAB_DESC='the hit stream on an EXPR/RETURN site is not refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6036."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (s->hit_stream && (s->op != MF_OP_FIND || s->form != MF_FORM_STMT ||'
SAB_AFTER='    if (0 && s->hit_stream && (s->op != MF_OP_FIND || s->form != MF_FORM_STMT ||   /* SABOTAGE S6036 */'
