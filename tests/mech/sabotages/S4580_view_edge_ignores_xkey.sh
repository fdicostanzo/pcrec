#!/usr/bin/env bash
# S4580 ([FLAG-DEMOTE] C2, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the scan-edge pass stops reading the view-edge key, so the lever is a no-op
# Figure: bash tests/mech/run_sabotage_matrix.sh S4580 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4580-view_edge_ignores_xkey'
SAB_FILE='src/opt/scanedge.c'
SAB_SUITES='scanedge'
SAB_DESC='the scan-edge pass stops reading the view-edge key, so the lever is a no-op'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4580.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    bool vedge = !pcrec_cx_xhas(cx, PCREC_XKEY(VIEW_EDGE));'
SAB_AFTER='    bool vedge = true;   /* SABOTAGE S4580 */'
