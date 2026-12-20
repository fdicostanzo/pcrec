#!/usr/bin/env bash
# S4578 ([FLAG-DEMOTE] C2, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the counter rung stops reading the counter key at its emission site, so the lever is a no-op there
# Figure: bash tests/mech/run_sabotage_matrix.sh S4578 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4578-counter_rung_ignores_xkey'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='counterkdiff'
SAB_DESC='the counter rung stops reading the counter key at its emission site, so the lever is a no-op there'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4578.'
SAB_EXPECT=DETECTED
SAB_COUNT=2
SAB_BEFORE='    if (!pcrec_cx_xhas(v->cx, PCREC_XKEY(COUNTER)) && vm_counter_fits(v, a)) {'
SAB_AFTER='    if (1 && vm_counter_fits(v, a)) {   /* SABOTAGE S4578 */'
