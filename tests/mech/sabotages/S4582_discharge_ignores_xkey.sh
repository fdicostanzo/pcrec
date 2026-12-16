#!/usr/bin/env bash
# S4582 ([FLAG-DEMOTE] C3, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the free discharge stops reading the atomic-discharge key, so the lever is a no-op
# Figure: bash tests/mech/run_sabotage_matrix.sh S4582 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4582-discharge_ignores_xkey'
SAB_FILE='src/opt/atomic.c'
SAB_SUITES='atomicdiff'
SAB_DESC='the free discharge stops reading the atomic-discharge key, so the lever is a no-op'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4582.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(cx, PCREC_XKEY(ATOMIC_DISCHARGE))) return root;'
SAB_AFTER='    if (0) return root;   /* SABOTAGE S4582 */'
