#!/usr/bin/env bash
# S6072 -- R-70 / review r444 CODE-1: wf_check no longer calls kit_stream_check, so a WINDOW site (every pcrec FIND
# is one; mf_define skips site_check when the family routes) with a bad hit_stream renders unrefused. S6035/S6036
# plant the shared function body and are seen by g2_gen's WINDOWLESS refusal table, which never reaches this call.
# (Lane r70fix, 2026-12-31; id from main, R-10.)
# Detector: memfn/tests/run_g2_win.sh (arm g2win): g2_win_gen's `G2WSTREAM refused` range and frame cases go
# unrefused (their equality check, 2 of 2, goes red; the control still renders).
SAB_ID="S6072-hit-stream-window-unchecked"
SAB_FILE="memfn/src/window_check.c"
SAB_SUITES="g2win"
SAB_DESC='a window site with a bad hit_stream is not refused by wf_check'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6072."
SAB_EXPECT=DETECTED
# Reach: the detector is G2's own window cases, which build the site and call mf_emit themselves (no pcrec compile,
# so no SAB_REACH probe: under a fake compiler the case runs the same); its population is the cases, their control
# and the runner's equality check at HEAD.
SAB_REACH_POP='memfn/tests/g2/g2_win_gen.c|\{ "range", 2, 0, "`hit_stream` is not 0 or 1" \},|1
memfn/tests/g2/g2_win_gen.c|printf\("G2WSTREAM refused %s: \\"%s\\"\\n", hs\[v\]\.nm, err\);|1
memfn/tests/run_g2_win.sh|if \[ "\$ws1" = 1 \] && \[ "\$ws2" = 2 \]; then tp=|1'
SAB_COUNT=1
SAB_BEFORE='    const char *why_stream = kit_stream_check(s);'
SAB_AFTER='    const char *why_stream = NULL;   /* SABOTAGE S6072: wf_check skips kit_stream_check */'
