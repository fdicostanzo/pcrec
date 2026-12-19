#!/usr/bin/env bash
# S4581 ([FLAG-DEMOTE] C3, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the possessification pass stops reading the possessify key, so the lever is a no-op
# Figure: bash tests/mech/run_sabotage_matrix.sh S4581 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4581-possessify_ignores_xkey'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='possdiff'
SAB_DESC='the possessification pass stops reading the possessify key, so the lever is a no-op'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4581.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(cx, PCREC_XKEY(POSSESSIFY))) return;'
SAB_AFTER='    if (0) return;   /* SABOTAGE S4581 */'
