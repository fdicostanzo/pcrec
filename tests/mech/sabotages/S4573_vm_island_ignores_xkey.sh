#!/usr/bin/env bash
# S4573 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- the VM island builder stops reading the alt-island key, so the lever is a no-op
# Figure: bash tests/mech/run_sabotage_matrix.sh S4573 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4573-vm_island_ignores_xkey'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='island'
SAB_DESC='the VM island builder stops reading the alt-island key, so the lever is a no-op'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4573.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(v->cx, PCREC_XKEY(ALT_ISLAND))) return false;'
SAB_AFTER='    if (0) return false;   /* SABOTAGE S4573 */'
