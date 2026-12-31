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
# Reach: the detector is G2's own refusal case, which builds the site and calls mf_emit itself (no pcrec compile,
# so no SAB_REACH probe: under a fake compiler the case runs the same); its population is the case at HEAD (s0, an
# EXPR/RETURN site whose render control is the table's baseline control).
SAB_REACH_POP='memfn/tests/g2/g2_gen.c|CASE\("hit-stream-off-stmt", +s\.hit_stream = 1\)|1
memfn/tests/g2/g2_gen.c|PASS refusal-control: the unperturbed baseline renders|1'
SAB_COUNT=1
SAB_BEFORE='    if (s->hit_stream && (s->op != MF_OP_FIND || s->form != MF_FORM_STMT ||'
SAB_AFTER='    if (0 && s->hit_stream && (s->op != MF_OP_FIND || s->form != MF_FORM_STMT ||   /* SABOTAGE S6036 */'
