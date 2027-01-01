#!/usr/bin/env bash
# S6035 -- R-70: kit_stream_check no longer refuses a hit_stream that is not 0 or 1 (MF_SITE_ABI 32's fact).
# (Lane r70, 2026-12-31.)
# Detector: memfn/tests/run_g2_gate.sh (arm g2gate): g2_gen's refusal table case `hit-stream-not-0-or-1` renders.
SAB_ID="S6035-hit-stream-range-unchecked"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="g2gate"
SAB_DESC='a hit_stream of 2 is not refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6035."
SAB_EXPECT=DETECTED
# Reach: the detector is G2's own refusal case, which builds the site and calls mf_emit itself (no pcrec compile,
# so no SAB_REACH probe: under a fake compiler the case runs the same); its population is the case and its render
# control at HEAD.
SAB_REACH_POP='memfn/tests/g2/g2_gen.c|CASE\("hit-stream-not-0-or-1", +\(s\.form = MF_FORM_STMT, s\.handoff = MF_H_ASSIGN, s\.hit_stream = 2\)\)|1
memfn/tests/g2/g2_gen.c|refusal-control hit-stream: a FIND/STMT/ASSIGN site with hit_stream 1 renders|1'
SAB_COUNT=1
SAB_BEFORE='    if (s->hit_stream > 1) return "`hit_stream` is not 0 or 1";'
SAB_AFTER='    if (0 && s->hit_stream > 1) return "`hit_stream` is not 0 or 1";   /* SABOTAGE S6035 */'
