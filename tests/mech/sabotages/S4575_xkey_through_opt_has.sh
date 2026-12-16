#!/usr/bin/env bash
# S4575 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- an internal key passed to the public-bit accessor (pcrec_opt_has): a key SET is a struct, an incompatible argument type on every gcc
# Figure: bash tests/mech/run_sabotage_matrix.sh S4575 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4575-xkey_through_opt_has'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='core'
SAB_DESC='an internal key passed to the public-bit accessor (pcrec_opt_has): a key SET is a struct, an incompatible argument type on every gcc'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4575.'
SAB_EXPECT=BUILD-REFUSED
SAB_REFUSAL_RE='error: incompatible type for argument 2 of .pcrec_opt_has'
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(v->cx, PCREC_XKEY(ALT_ISLAND))) return false;'
SAB_AFTER='    if (pcrec_opt_has(v->cx->opt, v->cx->xdeny)) return false;   /* SABOTAGE S4575 */'
