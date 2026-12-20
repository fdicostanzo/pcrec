#!/usr/bin/env bash
# S4574 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- an internal key read as a public flags bit (flags & xdeny): the types refuse the mix at build time
# Figure: bash tests/mech/run_sabotage_matrix.sh S4574 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4574-xkey_mixed_with_flags'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='core'
SAB_DESC='an internal key read as a public flags bit (flags & xdeny): the types refuse the mix at build time'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4574.'
SAB_EXPECT=BUILD-REFUSED
SAB_REFUSAL_RE='invalid operands to binary &.*PcrecXSet'
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(v->cx, PCREC_XKEY(ALT_ISLAND))) return false;'
SAB_AFTER='    if (v->cx->opt->flags & v->cx->xdeny) return false;   /* SABOTAGE S4574 */'
