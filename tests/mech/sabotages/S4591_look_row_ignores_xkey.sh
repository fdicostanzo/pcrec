#!/usr/bin/env bash
# S4591 ([FLAG-DEMOTE] C5, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the lookaround lowering walk (look_row_admits) stops reading a row internal key, so the ctx-node lever no longer makes row 1 transparent and one-character lookarounds stay context nodes
# Figure: bash tests/mech/run_sabotage_matrix.sh S4591 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4591-look_row_ignores_xkey'
SAB_FILE='src/parse/ctxnode.c'
SAB_SUITES='ctxnode'
SAB_DESC='the lookaround lowering walk (look_row_admits) stops reading a row internal key, so the ctx-node lever no longer makes row 1 transparent and one-character lookarounds stay context nodes'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4591.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_denied(pcrec_cx_denies(cx), r->deny, r->xdeny)) return false;'
SAB_AFTER='    if (pcrec_opt_has(cx->opt, r->deny)) return false;   /* SABOTAGE S4591 */'
