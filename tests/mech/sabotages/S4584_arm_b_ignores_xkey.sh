#!/usr/bin/env bash
# S4584 ([FLAG-DEMOTE] C3, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- possessify arm B stops reading the poss-bref-first key, so the lever is a no-op
# Figure: bash tests/mech/run_sabotage_matrix.sh S4584 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4584-arm_b_ignores_xkey'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='possdiff'
SAB_DESC='possessify arm B stops reading the poss-bref-first key, so the lever is a no-op'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4584.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    q->arm_b = !pcrec_cx_xhas(cx, PCREC_XKEY(POSS_BREF_FIRST));'
SAB_AFTER='    q->arm_b = true;   /* SABOTAGE S4584 */'
