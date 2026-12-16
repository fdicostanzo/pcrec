#!/usr/bin/env bash
# S4577 ([FLAG-DEMOTE] C2, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the revdet analysis pass stops reading the revdet key, so the lever is a no-op
# Figure: bash tests/mech/run_sabotage_matrix.sh S4577 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4577-revdet_ignores_xkey'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='rungdiff'
SAB_DESC='the revdet analysis pass stops reading the revdet key, so the lever is a no-op'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4577.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(cx, PCREC_XKEY(REVDET))) return;'
SAB_AFTER='    if (0) return;   /* SABOTAGE S4577 */'
