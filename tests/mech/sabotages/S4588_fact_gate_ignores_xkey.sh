#!/usr/bin/env bash
# S4588 ([FLAG-DEMOTE] C4, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the fact gate stops reading the internal-key deny column, so the vm-anchor-bound and end-window levers no longer empty their facts
# Figure: bash tests/mech/run_sabotage_matrix.sh S4588 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4588-fact_gate_ignores_xkey'
SAB_FILE='src/facts/facts.c'
SAB_SUITES='facts prechecks'
SAB_DESC='the fact gate stops reading the internal-key deny column, so the vm-anchor-bound and end-window levers no longer empty their facts'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4588.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (d || pcrec_cx_xhas(cx, pf_xdeny[f])) {'
SAB_AFTER='    if (d) {   /* SABOTAGE S4588 */'
