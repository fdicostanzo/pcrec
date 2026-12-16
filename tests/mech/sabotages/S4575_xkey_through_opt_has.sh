#!/usr/bin/env bash
# S4575 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- an internal key passed to the public-bit accessor (pcrec_opt_has): pointer-to-integer conversion is an error on gcc >= 14
# Figure: bash tests/mech/run_sabotage_matrix.sh S4575 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4575-xkey_through_opt_has'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='core'
SAB_DESC='an internal key passed to the public-bit accessor (pcrec_opt_has): pointer-to-integer conversion is an error on gcc >= 14'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4575.'
SAB_EXPECT=BUILD-REFUSED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(v->cx, PCREC_XKEY(ALT_ISLAND))) return false;'
SAB_AFTER='    if (pcrec_opt_has(v->cx->opt, PCREC_XKEY(ALT_ISLAND))) return false;   /* SABOTAGE S4575 */'
